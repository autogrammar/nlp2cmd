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
        self.print_markdown_block(text, language=language, console=self.console)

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
                        stream.print(f"{'[stderr] ' if name == 'stderr' else ''}{line.rstrip()}")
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
        attempts = []
        current_command = command
        discovery_attempts = 0
        
        # Initialize resource discovery manager if enabled
        resource_discovery = None
        if use_resource_discovery:
            try:
                from nlp2cmd.exploration.resource_discovery import (
                    ResourceDiscoveryManager,
                    get_resource_discovery_manager,
                )
                resource_discovery = get_resource_discovery_manager()
                resource_discovery.console = self.console
            except Exception:
                pass
        
        # Lazy-load validator and repair once per run_with_recovery call
        _validator = None
        _repairer = None
        try:
            from nlp2cmd.llm.validator import LLMValidator
            _validator = LLMValidator()
        except Exception:
            pass
        try:
            from nlp2cmd.llm.repair import LLMRepair
            _repairer = LLMRepair()
        except Exception:
            pass

        for attempt in range(self.max_retries + 1):
            if attempt > 0:
                if not self.plain_output:
                    self.console.print(f"\n[yellow]Retry attempt {attempt}/{self.max_retries}[/yellow]")
            
            confirmed = self.confirm_command(current_command)
            if confirmed is None:
                return ExecutionResult(
                    success=False,
                    command=current_command,
                    exit_code=0,
                    error_context="User cancelled",
                )
            current_command = confirmed
            result = self.run_command(current_command)

            # ── LLM Validator: check output against user intent ──────────────
            full_output = (result.stdout or "") + (result.stderr or "")
            if _validator and full_output.strip():
                verdict = _validator.validate(
                    query=original_query,
                    command=current_command,
                    output=full_output,
                )
                if not verdict.skipped and not self.plain_output:
                    from nlp2cmd.cli.markdown_output import print_yaml_block
                    verdict_info: dict = {
                        "llm_validator": verdict.verdict,
                        "score": round(verdict.score, 2),
                        "reason": verdict.reason,
                        "model": verdict.model,
                    }
                    print_yaml_block(verdict_info, console=self.console)

                if not verdict.skipped and not verdict.passed:
                    # ── LLM Repair: get improved command from cloud LLM ──────
                    if _repairer and _repairer.is_configured:
                        if not self.plain_output:
                            self.console.print(
                                "[yellow]🔧 Validator failed — calling LLM Repair...[/yellow]"
                            )
                        repair = _repairer.repair(
                            query=original_query,
                            command=current_command,
                            full_output=full_output,
                            verdict=verdict.verdict,
                            validator_reason=verdict.reason,
                        )
                        if not self.plain_output:
                            from nlp2cmd.cli.markdown_output import print_yaml_block
                            repair_info: dict = {
                                "llm_repair": "applied" if repair.success else "skipped",
                                "improved_command": repair.improved_command or "",
                                "reason": repair.reason,
                                "patches": repair.patches_applied,
                                "model": repair.model,
                            }
                            print_yaml_block(repair_info, console=self.console)

                        if repair.success and repair.improved_command:
                            # Dedup: if repair returns the same command, the
                            # validator was likely wrong — stop retrying.
                            if repair.improved_command.strip() == current_command.strip():
                                if not self.plain_output:
                                    self.console.print(
                                        "[dim]Repair returned same command — "
                                        "skipping further retries[/dim]"
                                    )
                                break
                            # Offer / auto-use improved command on next attempt
                            if attempt < self.max_retries:
                                current_command = repair.improved_command
                                attempts.append(current_command)
                                continue

            if result.success:
                # Feed validated command back to evolutionary cache
                if _validator and original_query:
                    try:
                        from nlp2cmd.generation.evolutionary_cache import (
                            EvolutionaryCache, fingerprint, fuzzy_fingerprint,
                            detect_domain,
                        )
                        from datetime import datetime
                        _ec = EvolutionaryCache(enable_llm=False)
                        fp = fingerprint(original_query)
                        if fp not in _ec.entries:
                            now = datetime.now().isoformat()
                            _ec.entries[fp] = {
                                "query": original_query,
                                "domain": detect_domain(original_query),
                                "command": current_command,
                                "model": "validated_run",
                                "hits": 1,
                                "created": now,
                                "last_used": now,
                            }
                            _ec.fuzzy_index[fuzzy_fingerprint(original_query)] = fp
                            _ec.save()
                    except Exception:
                        pass
                return result
            
            attempts.append(current_command)
            
            if attempt < self.max_retries:
                # First: Try resource discovery for missing resources
                if resource_discovery and result.stderr:
                    recovered, new_command = resource_discovery.handle_execution_failure(
                        current_command,
                        result.stderr,
                        discovery_attempts,
                    )
                    if recovered and new_command:
                        current_command = new_command
                        discovery_attempts += 1
                        if not self.plain_output:
                            self.print_markdown_block(
                                f"🔄 Retrying with discovered resource",
                                language="text",
                                console=self.console,
                            )
                        continue
                
                # Second: Try LLM-assisted recovery
                context = RecoveryContext(
                    original_query=original_query,
                    executed_command=current_command,
                    error_output=result.stderr or result.stdout,
                    exit_code=result.exit_code,
                    previous_attempts=attempts,
                )

                explorer_suggestion = self._maybe_explore_missing_resource(context)
                if explorer_suggestion and explorer_suggestion != current_command:
                    suggestion = explorer_suggestion
                else:
                    suggestion = self.get_recovery_suggestion(context)
                
                if suggestion:
                    if not self.plain_output:
                        self.print_markdown_block(f"```bash", language="bash", console=self.console)
                        # Use cached syntax highlighting for better performance
                        from nlp2cmd.cli.syntax_cache import get_cached_syntax
                        syntax = get_cached_syntax(f"# 💡 Suggested recovery:\n {suggestion}", "bash", theme="monokai", line_numbers=False)
                        self.console.print(syntax)
                        self.print_markdown_block(f"```", language="bash", console=self.console)
                        self.print_markdown_block("", language="bash", console=self.console)
                    
                    if on_suggestion:
                        if on_suggestion(suggestion):
                            current_command = suggestion
                            continue
                    else:
                        if self.auto_confirm:
                            # Do not auto-execute comment-only "suggestions" (they are informational).
                            if suggestion.lstrip().startswith("#"):
                                break
                            current_command = suggestion
                            continue

                        response = self.console.input(
                            "[yellow]Try this suggestion? [Y/n/c(ustom)]: [/yellow]"
                        ).strip().lower()
                        
                        if response in ("", "y", "yes", "tak"):
                            current_command = suggestion
                            continue
                        elif response in ("c", "custom", "własne"):
                            custom = self.console.input("[cyan]Enter custom command: [/cyan]").strip()
                            if custom:
                                current_command = custom
                                continue
                
                if self.auto_confirm:
                    break

                response = self.console.input(
                    "[yellow]Retry with modified command? [y/N]: [/yellow]"
                ).strip().lower()
                
                if response in ("y", "yes", "tak"):
                    custom = self.console.input("[cyan]Enter command: [/cyan]").strip()
                    if custom:
                        current_command = custom
                        continue
            
            break
        
        return result
