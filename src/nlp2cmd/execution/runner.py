"""
Execution runner with interactive error handling and LLM-assisted recovery.

Provides:
- Command execution with real-time logging
- Error detection and classification
- LLM integration for suggesting recovery commands
- Automatic app2schema discovery for new commands
- Automatic resource discovery for missing files/directories/endpoints
"""

from __future__ import annotations

import importlib
import queue
import subprocess
import sys
import threading
import time
import re
from dataclasses import dataclass, field
from collections.abc import Iterator
from typing import Any, Optional, Callable
from pathlib import Path

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.live import Live
    from rich.text import Text
    from rich.syntax import Syntax
except Exception:  # pragma: no cover
    class Console:  # type: ignore
        def print(self, *args, **kwargs):
            try:
                builtins_print = __builtins__["print"] if isinstance(__builtins__, dict) else print
                builtins_print(*args)
            except Exception:
                return

        def input(self, *args, **kwargs):
            return ""

    class Panel:  # type: ignore
        def __init__(self, renderable, *args, **kwargs):
            self.renderable = renderable

    class Text(str):  # type: ignore
        pass

    class Syntax:  # type: ignore
        def __init__(self, code, *args, **kwargs):
            self.code = code

    class Live:  # type: ignore
        def __init__(self, *args, **kwargs):
            return

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def update(self, *args, **kwargs):
            return


@dataclass
class ExecutionResult:
    """Result of command execution."""
    success: bool
    command: str
    exit_code: int = 0
    stdout: str = ""
    stderr: str = ""
    duration_ms: float = 0.0
    error_context: Optional[str] = None


@dataclass
class RecoveryContext:
    """Context for LLM-assisted error recovery."""
    original_query: str
    executed_command: str
    error_output: str
    exit_code: int
    previous_attempts: list[str] = field(default_factory=list)
    environment_info: dict[str, Any] = field(default_factory=dict)


# Programs that only read. Only these are repeated without a question with another path.
_READING_PROGRAMS = frozenset(
    "cat cmp cut diff du egrep fgrep file find grep head jq less ls md5sum more nl readlink realpath rg "
    "sha256sum stat strings tac tail tree wc".split()
)
_FIND_CHANGES = re.compile(r"\s-(?:delete|exec|ok|fprint|fls)")
# Commands that nlp2cmd or a model proposes and that never start without a question: they
# need more rights, remove or change something, or run downloaded text.
_NEEDS_CONSENT = re.compile(
    r"(?<![\w./-])(?:[\w.-]*/)*"
    r"(?:sudo|doas|su|pkexec|rm|rmdir|unlink|mv|dd|shred|truncate|mkfs[.\w]*|wipefs|fdisk|parted|"
    r"chmod|chown|kill|pkill|killall|reboot|shutdown|halt|poweroff|systemctl|service|crontab|"
    r"iptables|eval|tee|(?:ba|da|z)?sh|"
    r"clean|reset|checkout|push|restore|prune|uninstall|purge|autoremove|drop|delete|remove|down)(?![\w.-])"
    r"|\s-delete\b|\bsed\b.*\s(?:-i|--in-place)"
    r"|>\s*(?!&|/dev/null\b)\S",
    re.IGNORECASE,
)


def _only_reads(command: str) -> bool:
    if re.search(r"[<>;&`\n]|\$\(", command):
        return False
    programs = [part.split()[:1] for part in command.split("|")]
    if ["find"] in programs and _FIND_CHANGES.search(command):
        return False
    return all(program and program[0] in _READING_PROGRAMS for program in programs)


def _is_comment(suggestion: str) -> bool:
    """Whether the suggestion is only an explanation, such as "# Install 'jq'"."""
    return all(line.lstrip().startswith("#") for line in suggestion.splitlines() if line.strip())


def _create(module: str, name: str) -> Any:
    """An optional component, or None if it is not available."""
    try:
        return getattr(importlib.import_module(module), name)()
    except Exception:
        return None


def _write(target: Any, text: str) -> None:
    target.write(text)
    target.flush()


def _read_lines(process: subprocess.Popen, timeout: Optional[float]) -> Iterator[tuple[str, str]]:
    """Yield ("stdout" or "stderr", line) until the process ends.

    Each stream has its own thread, so a full pipe of one stream cannot block
    the other one.
    """
    deadline = None if timeout is None else time.monotonic() + timeout
    lines: queue.Queue[tuple[str, Optional[str]]] = queue.Queue(maxsize=1000)

    def remaining() -> Optional[float]:
        if deadline is None:
            return None
        left = deadline - time.monotonic()
        if left <= 0:
            raise subprocess.TimeoutExpired(process.args, timeout)
        return left

    def read(name: str) -> None:
        for line in getattr(process, name):
            lines.put((name, line))
        lines.put((name, None))

    for name in ("stdout", "stderr"):
        threading.Thread(target=read, args=(name,), daemon=True).start()
    open_streams = 2
    while open_streams:
        try:
            name, line = lines.get(timeout=remaining())
        except queue.Empty:
            raise subprocess.TimeoutExpired(process.args, timeout) from None
        if line is None:
            open_streams -= 1
        else:
            yield name, line
    process.wait(timeout=remaining())


class ExecutionRunner:
    """
    Execute commands with logging, error handling, and LLM-assisted recovery.
    
    Features:
    - Real-time output streaming
    - Error detection and classification
    - LLM integration for suggesting recovery commands
    - Interactive confirmation before execution
    """

    @property
    def console(self) -> Console:
        return self._console

    @console.setter
    def console(self, value: Console) -> None:
        self._console = value
    
    def __init__(
        self,
        console: Optional[Console] = None,
        auto_confirm: bool = False,
        max_retries: int = 3,
        plain_output: bool = False,
        llm_client: Optional[Any] = None,
    ):
        """
        Initialize execution runner.
        
        Args:
            console: Rich console for output (creates new if None)
            auto_confirm: Skip confirmation prompts
            max_retries: Maximum number of retry attempts
            llm_client: Optional LLM client for error recovery suggestions
        """
        self._console = console or Console()
        self.auto_confirm = auto_confirm
        self.max_retries = max_retries
        self.plain_output = plain_output
        self.llm_client = llm_client
        self.execution_history: list[ExecutionResult] = []
        self._edited_command: Optional[str] = None
        
        # Initialize global command history
        self._cmd_history = None
        try:
            from nlp2cmd.history.tracker import get_global_history
            self._cmd_history = get_global_history()
        except Exception:
            pass
        
        # Import inside method to avoid circular dependency
        from nlp2cmd.cli.syntax_cache import get_cached_syntax
        self.get_cached_syntax = get_cached_syntax
        
        from nlp2cmd.cli.markdown_output import print_markdown_block, MarkdownBlockStream
        self.print_markdown_block = print_markdown_block
        self.MarkdownBlockStream = MarkdownBlockStream
    
    def run_command(
        self,
        command: str,
        cwd: Optional[Path] = None,
        env: Optional[dict[str, str]] = None,
        timeout: Optional[float] = None,
        stream_output: bool = True,
    ) -> ExecutionResult:
        """
        Execute a shell command with real-time output.
        
        Args:
            command: Shell command to execute
            cwd: Working directory
            env: Environment variables
            timeout: Timeout in seconds
            stream_output: Stream output in real-time
        
        Returns:
            ExecutionResult with output and status
        """
        start_time = time.time()
        if not self.plain_output:
            self._print_block(f"$ {command}", "bash")

        run = self._run_streaming if stream_output else self._run_collecting
        try:
            exit_code, stdout, stderr = run(command, timeout, cwd=cwd, env=env)
        except subprocess.TimeoutExpired:
            return self._not_completed(
                command, start_time, "Command timed out", "Timeout", f"Command timed out after {timeout}s"
            )
        except Exception as e:
            return self._not_completed(command, start_time, str(e), str(e), f"Execution error: {e}")

        success = exit_code == 0
        result = ExecutionResult(
            success=success,
            command=command,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_ms=(time.time() - start_time) * 1000,
            error_context=None if success else stderr,
        )
        self.execution_history.append(result)
        self._record_in_history(result)
        if not self.plain_output:
            self._print_block(
                f"✓ Command completed in {result.duration_ms:.1f}ms"
                if success
                else f"✗ Command failed with exit code {exit_code}",
                "text",
            )
        return result

    def _print_block(self, text: str, language: str) -> None:
        self.print_markdown_block(text, language=language, console=self.console, markup=False)

    def _not_completed(
        self, command: str, start_time: float, stderr: str, error_context: str, message: str
    ) -> ExecutionResult:
        """Report a command that did not start or did not end in time."""
        result = ExecutionResult(
            success=False,
            command=command,
            exit_code=-1,
            stderr=stderr,
            duration_ms=(time.time() - start_time) * 1000,
            error_context=error_context,
        )
        self.execution_history.append(result)
        if self.plain_output:
            _write(sys.stderr, f"{message}\n")
        else:
            self._print_block(f"✗ {message}", "text")
        return result

    def _record_in_history(self, result: ExecutionResult) -> None:
        if not self._cmd_history:
            return
        try:
            self._cmd_history.record(
                query=result.command,  # For shell commands, the command is the query
                dsl="shell",
                command=result.command,
                success=result.success,
                exit_code=result.exit_code,
                duration_ms=result.duration_ms,
                error=result.error_context,
            )
        except Exception:
            pass

    def _run_collecting(self, command: str, timeout: Optional[float], **options: Any) -> tuple[int, str, str]:
        """Run the command and show its output when it ends."""
        done = subprocess.run(
            command, shell=True, capture_output=True, text=True, errors="replace", timeout=timeout, **options
        )
        for text, title, target in ((done.stdout, "", sys.stdout), (done.stderr, "[stderr]\n", sys.stderr)):
            if text and self.plain_output:
                _write(target, text)
            elif text:
                self._print_block(f"{title}{text}", "bash")
        return done.returncode, done.stdout, done.stderr

    def _run_streaming(self, command: str, timeout: Optional[float], **options: Any) -> tuple[int, str, str]:
        """Run the command and show each line when it arrives."""
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            errors="replace",
            **options,
        )
        output: dict[str, list[str]] = {"stdout": [], "stderr": []}
        try:
            if self.plain_output:
                for name, line in _read_lines(process, timeout):
                    output[name].append(line)
                    _write(getattr(sys, name), line)
            else:
                with self.MarkdownBlockStream(console=self.console, language="bash") as stream:
                    for name, line in _read_lines(process, timeout):
                        output[name].append(line)
                        stream.print(f"{'[stderr] ' if name == 'stderr' else ''}{line.rstrip()}", markup=False)
        except Exception:
            process.kill()
            process.wait()
            raise
        return process.returncode, "".join(output["stdout"]), "".join(output["stderr"])

    def confirm_command(self, command: str) -> Optional[str]:
        """Ask the user to confirm a command.

        Returns the command to execute, which the user may have edited, or None.
        """
        self._edited_command = None
        if not self.confirm_execution(command):
            return None
        return self._edited_command or command

    def confirm_execution(self, command: str) -> bool:
        """
        Ask user to confirm command execution.

        The user can edit the command: use confirm_command to get the result.
        
        Args:
            command: Command to be executed
        
        Returns:
            True if user confirms, False otherwise
        """
        if self.plain_output and self.auto_confirm:
            return True

        if not self.plain_output:
            print("```bash")
            # Use cached syntax highlighting for better performance
            from nlp2cmd.cli.syntax_cache import get_cached_syntax
            syntax = get_cached_syntax(command, "bash", theme="monokai", line_numbers=False)
            self.console.print(syntax)
            print("```")
            print()

            if self.auto_confirm:
                return True
        else:
            sys.stderr.write(command.rstrip() + "\n")
            sys.stderr.flush()

        response = self.console.input("[yellow]Execute this command? [Y/n/e(dit)]: [/yellow]").strip().lower()
        
        if response in ("", "y", "yes", "tak"):
            return True
        elif response in ("n", "no", "nie"):
            return False
        elif response in ("e", "edit", "edytuj"):
            new_command = self.console.input("[cyan]Enter modified command: [/cyan]").strip()
            if new_command:
                self._edited_command = new_command
                return self.confirm_execution(new_command)
            return False
        else:
            return False
    
    def get_recovery_suggestion(self, context: RecoveryContext) -> Optional[str]:
        """
        Get LLM-assisted recovery suggestion based on error context.
        
        Args:
            context: Recovery context with error information
        
        Returns:
            Suggested recovery command or None
        """
        if not self.llm_client:
            return self._get_heuristic_suggestion(context)
        
        try:
            prompt = self._build_recovery_prompt(context)
            response = self.llm_client.generate(prompt)
            return self._parse_recovery_response(response)
        except Exception as e:
            self.console.print(f"[yellow]LLM recovery failed: {e}[/yellow]")
            return self._get_heuristic_suggestion(context)
    
    def _build_recovery_prompt(self, context: RecoveryContext) -> str:
        """Build prompt for LLM recovery suggestion."""
        return f"""You are a command-line assistant. The user tried to execute a command that failed.

Original user query: {context.original_query}
Executed command: {context.executed_command}
Exit code: {context.exit_code}
Error output:
{context.error_output}

Previous attempts: {context.previous_attempts}

Suggest a single command to fix this issue or an alternative approach.
Respond with ONLY the command, no explanation.
If the issue requires installing a package, suggest the installation command.
If the command syntax was wrong, provide the corrected command.
"""
    
    def _parse_recovery_response(self, response: str) -> Optional[str]:
        """Parse LLM response to extract command."""
        lines = response.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                if line.startswith('```'):
                    continue
                return line
        return None

    def _maybe_explore_missing_resource(self, context: RecoveryContext) -> Optional[str]:
        error = (context.error_output or "").lower()
        if "no such file or directory" not in error and "cannot access" not in error:
            return None

        cmd = context.executed_command or ""
        tokens = cmd.split()
        if not tokens:
            return None

        missing: str | None = None
        for t in tokens[1:]:
            if t.startswith("-"):
                continue
            if t.startswith(("/", "./", "../", "~")):
                missing = t
                break

        if not missing:
            m = re.search(r"\s([./~][^\s]+)", cmd)
            if m:
                missing = m.group(1)

        if not missing:
            return None

        try:
            missing_expanded = str(Path(missing).expanduser())
        except Exception:
            missing_expanded = missing

        try:
            from nlp2cmd.exploration import explore

            search_term = Path(missing_expanded).name or missing_expanded
            result = explore(".", intent="file", search_term=search_term)
        except Exception:
            return None

        if not getattr(result, "success", False) or not getattr(result, "target", None):
            return None

        candidate_path = getattr(result.target, "path", None)
        if not isinstance(candidate_path, str) or not candidate_path.strip():
            return None

        try:
            from nlp2cmd.cli.markdown_output import print_yaml_block

            print_yaml_block(
                {
                    "status": "explorer_suggested_resource",
                    "space_type": "disk",
                    "intent": "file",
                    "missing": missing,
                    "candidate": candidate_path,
                },
                console=self.console,
            )
        except Exception:
            pass

        return cmd.replace(missing, candidate_path, 1)
    
    def _get_heuristic_suggestion(self, context: RecoveryContext) -> Optional[str]:
        """Get heuristic-based recovery suggestion."""
        error = context.error_output.lower()
        
        if "command not found" in error or "not found" in error:
            cmd_parts = context.executed_command.split()
            if cmd_parts:
                tool = cmd_parts[0]
                return f"# Install '{tool}' using your package manager (apt, brew, etc.)"
        
        if "permission denied" in error:
            return f"sudo {context.executed_command}"
        
        if "no such file or directory" in error:
            return "# Check if the file/directory exists"
        
        if "connection refused" in error or "could not connect" in error:
            return "# Check if the service is running"
        
        if "playwright" in error.lower():
            return "playwright install"
        
        return None
    
    def run_with_recovery(
        self,
        command: str,
        original_query: str,
        on_suggestion: Optional[Callable[[str], bool]] = None,
        use_resource_discovery: bool = True,
    ) -> ExecutionResult:
        """
        Execute command with automatic error recovery and resource discovery.
        
        When a command fails due to missing resources (files, directories,
        endpoints), automatically attempts to discover them using explorers.
        
        Args:
            command: Command to execute
            original_query: Original user query
            on_suggestion: Callback when recovery suggestion is made
            use_resource_discovery: Enable automatic resource discovery on failure
        
        Returns:
            Final ExecutionResult
        """
        discovery = None
        if use_resource_discovery:
            discovery = _create("nlp2cmd.exploration.resource_discovery", "get_resource_discovery_manager")
            if discovery:
                discovery.console = self.console
        validator = _create("nlp2cmd.llm.validator", "LLMValidator")
        repairer = _create("nlp2cmd.llm.repair", "LLMRepair")

        attempts: list[str] = []
        discoveries = 0
        for attempt in range(self.max_retries + 1):
            last = attempt == self.max_retries
            if attempt:
                self._say(f"\n[yellow]Retry attempt {attempt}/{self.max_retries}[/yellow]")

            confirmed = self.confirm_command(command)
            if confirmed is None:
                return ExecutionResult(
                    success=False, command=command, exit_code=0, error_context="User cancelled"
                )
            command = confirmed
            result = self.run_command(command)

            verdict = self._validate(validator, original_query, result)
            rejected = verdict is not None and not verdict.passed
            if rejected:
                improved = self._repair(repairer, original_query, result, verdict)
                if improved and improved.strip() == command.strip():
                    # The validator was probably wrong.
                    self._say("[dim]Repair returned same command — skipping further retries[/dim]")
                    break
                if improved and not last and self._may_start(improved):
                    command = improved
                    attempts.append(command)
                    continue

            if result.success:
                if validator and original_query and not rejected:
                    self._remember(original_query, command)
                break

            attempts.append(command)
            if last:
                break
            found = self._discover(discovery, result, discoveries)
            if found:
                discoveries += 1
                command = found
                continue
            next_command = self._choose_recovery(result, original_query, attempts, on_suggestion)
            if not next_command:
                break
            command = next_command

        return result

    def _say(self, message: str) -> None:
        if not self.plain_output:
            self.console.print(message)

    def _may_start(self, command: str) -> bool:
        """Whether a command that the user did not choose can start.

        Without auto_confirm the user is asked before each command.
        """
        if not self.auto_confirm or not _NEEDS_CONSENT.search(command):
            return True
        message = f"Not started without a confirmation: {command}"
        if self.plain_output:
            _write(sys.stderr, f"{message}\n")
        else:
            self._print_block(message, "text")
        return False

    def _validate(self, validator: Any, query: str, result: ExecutionResult) -> Any:
        """The verdict of the validator about the output, or None without a verdict."""
        output = (result.stdout or "") + (result.stderr or "")
        if not validator or not output.strip():
            return None
        verdict = validator.validate(query=query, command=result.command, output=output)
        if verdict.skipped:
            return None
        self._print_yaml(
            llm_validator=verdict.verdict,
            score=round(verdict.score, 2),
            reason=verdict.reason,
            model=verdict.model,
        )
        return verdict

    def _repair(self, repairer: Any, query: str, result: ExecutionResult, verdict: Any) -> Optional[str]:
        """A better command from the cloud model for a rejected one."""
        if not repairer or not repairer.is_configured:
            return None
        self._say("[yellow]🔧 Validator failed — calling LLM Repair...[/yellow]")
        repair = repairer.repair(
            query=query,
            command=result.command,
            full_output=(result.stdout or "") + (result.stderr or ""),
            verdict=verdict.verdict,
            validator_reason=verdict.reason,
        )
        self._print_yaml(
            llm_repair="applied" if repair.success else "skipped",
            improved_command=repair.improved_command or "",
            reason=repair.reason,
            patches=repair.patches_applied,
            model=repair.model,
        )
        return repair.improved_command if repair.success else None

    def _print_yaml(self, **values: Any) -> None:
        if self.plain_output:
            return
        from nlp2cmd.cli.markdown_output import print_yaml_block

        print_yaml_block(values, console=self.console)

    @staticmethod
    def _remember(query: str, command: str) -> None:
        """Save a command that worked in the evolutionary cache."""
        try:
            from datetime import datetime

            from nlp2cmd.generation.evolutionary_cache import (
                EvolutionaryCache,
                detect_domain,
                fingerprint,
                fuzzy_fingerprint,
            )

            cache = EvolutionaryCache(enable_llm=False)
            key = fingerprint(query)
            if key in cache.entries:
                return
            now = datetime.now().isoformat()
            cache.entries[key] = {
                "query": query,
                "domain": detect_domain(query),
                "command": command,
                "model": "validated_run",
                "hits": 1,
                "created": now,
                "last_used": now,
            }
            cache.fuzzy_index[fuzzy_fingerprint(query)] = key
            cache.save()
        except Exception:
            pass

    def _may_replace_path(self, command: str) -> bool:
        """Another file with the same name must not be changed without a question."""
        return not self.auto_confirm or _only_reads(command)

    def _discover(self, discovery: Any, result: ExecutionResult, discoveries: int) -> Optional[str]:
        """The command with the path of a resource that exists."""
        if not discovery or not result.stderr or not self._may_replace_path(result.command):
            return None
        recovered, command = discovery.handle_execution_failure(result.command, result.stderr, discoveries)
        if not (recovered and command):
            return None
        if not self.plain_output:
            self._print_block("🔄 Retrying with discovered resource", "text")
        return command

    def _choose_recovery(
        self,
        result: ExecutionResult,
        query: str,
        attempts: list[str],
        on_suggestion: Optional[Callable[[str], bool]],
    ) -> Optional[str]:
        """The next command, proposed by a tool or entered by the user, or None to stop."""
        context = RecoveryContext(
            original_query=query,
            executed_command=result.command,
            error_output=result.stderr or result.stdout,
            exit_code=result.exit_code,
            previous_attempts=attempts,
        )
        suggestion = None
        if self._may_replace_path(result.command):
            suggestion = self._maybe_explore_missing_resource(context)
        if not suggestion or suggestion == result.command:
            suggestion = self.get_recovery_suggestion(context)

        if suggestion:
            if not self.plain_output:
                self._print_block(f"# 💡 Suggested recovery:\n{suggestion}", "bash")
            chosen = self._accept_suggestion(suggestion, on_suggestion)
            if chosen:
                return chosen
        if self.auto_confirm or not self._ask_yes("[yellow]Retry with modified command? [y/N]: [/yellow]"):
            return None
        return self.console.input("[cyan]Enter command: [/cyan]").strip() or None

    def _accept_suggestion(
        self, suggestion: str, on_suggestion: Optional[Callable[[str], bool]]
    ) -> Optional[str]:
        if _is_comment(suggestion):
            return None  # an explanation for the user, there is nothing to start
        if on_suggestion:
            return suggestion if on_suggestion(suggestion) else None
        if self.auto_confirm:
            return suggestion if self._may_start(suggestion) else None
        response = self.console.input("[yellow]Try this suggestion? [Y/n/c(ustom)]: [/yellow]").strip().lower()
        if response in ("", "y", "yes", "tak"):
            return suggestion
        if response in ("c", "custom", "własne"):
            return self.console.input("[cyan]Enter custom command: [/cyan]").strip() or None
        return None

    def _ask_yes(self, question: str) -> bool:
        return self.console.input(question).strip().lower() in ("y", "yes", "tak")
