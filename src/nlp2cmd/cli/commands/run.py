"""
Run mode for NLP2CMD CLI.

Handles --run option: generate and execute command with error recovery.
Features:
- Generate command from natural language
- Execute with real-time output
- Detect errors and suggest recovery
- Interactive retry loop with LLM assistance
- Context-aware disambiguation from history
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from nlp2cmd.cli.helpers import (
    console,
    get_cached_syntax,
    print_yaml_block,
    _looks_like_log_input,
    _timed_default_no,
    _fallback_open_url_from_query,
    ExecutionRunner,
)
from nlp2cmd.web_schema.form_data_loader import FormDataLoader


def _run_doctor_fallback(*, only_output: bool = False) -> bool:
    """Run doctor --fix as a best-effort fallback. Returns True when no critical errors remain."""
    try:
        from nlp2cmd.cli.commands.doctor import run_doctor
        if not only_output:
            console.print("[yellow]🔧 Uruchamiam fallback: nlp2cmd doctor --fix[/yellow]")
        return bool(run_doctor(auto_fix=True, output_json=False))
    except Exception as e:
        if not only_output:
            console.print(f"[yellow]Doctor fallback failed: {e}[/yellow]")
        return False


@dataclass
class _Run:
    """Options of one run and the output helpers that respect them."""

    query: str
    dsl: str
    appspec: Optional[Path]
    auto_confirm: bool
    no_submit: bool
    execute_web: bool
    auto_install: bool
    auto_repair: bool
    only_output: bool
    verbose: bool
    video_fmt: Optional[str]

    def log(self, message: str, data: Any = None) -> None:
        if self.verbose:
            print_yaml_block({"verbose": message, "data": data}, console=console)

    def report(self, payload: dict[str, Any]) -> None:
        if not self.only_output:
            print_yaml_block(payload, console=console)

    def say(self, text: str) -> None:
        if not self.only_output:
            console.print(text)

    def show_code(self, code: str, language: str = "bash") -> None:
        if not self.only_output:
            _print_code(code, language)
            print()


def _print_code(code: str, language: str) -> None:
    print(f"```{language}")
    # Use cached syntax highlighting for better performance
    console.print(get_cached_syntax(code, language, theme="monokai", line_numbers=False))
    print("```")


def handle_run_mode(
    query: str,
    dsl: str,
    appspec: Optional[Path],
    auto_confirm: bool,
    no_submit: bool,
    execute_web: bool,
    auto_install: bool,
    auto_repair: bool,
    only_output: bool = False,
    verbose: bool = False,
    video_fmt: Optional[str] = None,
    video_duration: int = 3,
):
    """
    Handle --run option: generate and execute command with error recovery.
    
    Features:
    - Generate command from natural language
    - Execute with real-time output
    - Detect errors and suggest recovery
    - Interactive retry loop with LLM assistance
    - Context-aware disambiguation from history
    """
    run = _Run(
        query=query,
        dsl=dsl,
        appspec=appspec,
        auto_confirm=auto_confirm,
        no_submit=no_submit,
        execute_web=execute_web,
        auto_install=auto_install,
        auto_repair=auto_repair,
        only_output=only_output,
        verbose=verbose,
        video_fmt=video_fmt,
    )
    run.log("handle_run_mode started", {"query": query, "dsl": dsl})

    from nlp2cmd.bridge.query_input import attach_query_input

    attach_query_input(query, explain=False, verbose=verbose)
    _print_header(run)

    history_command = _choose_from_history(run)
    if history_command and _run_history_command(run, history_command):
        return

    run.say("\n[dim]Generating command...[/dim]")
    generated = _generate_command(run)
    if generated is None:
        return
    command, domain, intent = generated
    run.report({"status": "detected", "domain": domain, "intent": intent})

    if domain == "sql":
        _show_sql(run, command)
    elif _needs_browser(run, domain, intent):
        _run_in_browser(run)
    else:
        _run_in_shell(run, command)


def _print_header(run: _Run) -> None:
    if run.only_output:
        return
    run.show_code(f"# 🚀 Run Mode: {run.query}")
    # Show active LLM backend (OpenRouter / Ollama / fallback)
    try:
        from nlp2cmd.llm.info import format_llm_banner

        console.print(format_llm_banner())
    except Exception:
        pass  # banner is best-effort; never block generation
    print()


# ── History ──────────────────────────────────────────────────────────────


def _choose_from_history(run: _Run) -> str | None:
    """Offer similar queries from history; the chosen one replaces the query."""
    run.log("Step 0: Checking history for similar queries")
    try:
        from nlp2cmd.context.disambiguator import CommandDisambiguator

        disambiguator = CommandDisambiguator(console=console)
        result = disambiguator.disambiguate(run.query, auto_select=run.auto_confirm)
        run.log("History check result", {
            "from_history": result.from_history,
            "selected_command": bool(result.selected_command),
        })
        if result.from_history and result.selected_command:
            run.report(
                {
                    "status": "using_previous_command_from_history",
                    "selected_query": result.selected_query,
                }
            )
            run.query = result.selected_query
            return result.selected_command
    except Exception as e:
        run.log("History check failed", {"error": str(e)})
    return None


def _run_history_command(run: _Run, command: str) -> bool:
    """Execute a command from history. Returns False if it is blank."""
    run.log("Using history command", {"command": command[:100]})
    command = command.strip()
    try:
        payload = json.loads(command)
    except Exception:
        payload = None

    if isinstance(payload, dict) and payload.get("dsl") == "dom_dql.v1":
        run.log("Detected dom_dql.v1 command from history")
        _run_history_web_command(run, command, payload)
        return True
    if not command:
        return False
    run.show_code("# Using command from history\n " + command)
    _shell_runner(run).run_with_recovery(command, run.query)
    return True


def _run_history_web_command(run: _Run, command: str, payload: dict[str, Any]) -> None:
    """Execute a dom_dql.v1 command from history with Playwright."""
    if not run.auto_confirm and not run.execute_web:
        console.print(
            "\n[yellow]Selected history command is dom_dql.v1 and requires browser automation (Playwright).[/yellow]"
        )
        answer = console.input("[yellow]Execute via Playwright now? [Y/n]: [/yellow]").strip().lower()
        if answer in {"n", "no", "nie"}:
            console.print("[yellow]Cancelled by user[/yellow]")
            return

    run.show_code("# Using command from history\n " + command)
    try:
        from nlp2cmd.ir import ActionIR
        from nlp2cmd.pipeline_runner import PipelineRunner

        if not _playwright_ready(run):
            _fallback_open_url_from_query(run.query)
            return

        ir = ActionIR(
            action_id=str(payload.get("action") or payload.get("actions") or "history.dom"),
            dsl=command,
            dsl_kind="dom",  # type: ignore[arg-type]
            params={},
            output_format="raw",  # type: ignore[arg-type]
            confidence=1.0,
            explanation="history command: dom_dql.v1",
            metadata={},
        )
        runner = PipelineRunner(headless=False)
        result = runner.run(ir, dry_run=False, confirm=True)
        if _requires_confirmation(result):
            result = runner.run(ir, dry_run=False, confirm=True)
        if result.success:
            run.say(f"\n✅ Executed history web action in {result.duration_ms:.1f}ms")
        else:
            run.say(f"\n[red]✗ Failed to execute history command: {result.error}[/red]")
    except Exception as e:
        run.say(f"\n[red]✗ Failed to execute history command: {e}[/red]")


# ── Command generation ───────────────────────────────────────────────────


def _generate_command(run: _Run) -> tuple[str, str, str] | None:
    """Return command, domain and intent, or None if nothing is left to run."""
    if run.dsl != "auto":
        return _generate_with_adapter(run)

    from nlp2cmd.generation.pipeline import RuleBasedPipeline

    pipeline = RuleBasedPipeline()
    result = pipeline.process(run.query)
    if not result.success and run.auto_repair and not _looks_like_log_input(run.query):
        result = _repair_with_llm(run, pipeline) or result

    if not result.success:
        if run.only_output:
            sys.stderr.write("nlp2cmd: could not generate executable command\n")
            raise SystemExit(1)
        console.print(f"[red]✗ Could not generate command: {result.errors}[/red]")
        return None

    # Multi-step ActionPlan execution (browser + prompts + file updates)
    if result.domain == "multi_step" and getattr(result, "action_plan", None):
        _run_action_plan(run, result.action_plan, result.intent)
        return None
    return result.command, result.domain, result.intent


def _generate_with_adapter(run: _Run) -> tuple[str, str, str]:
    from nlp2cmd import NLP2CMD, adapters
    from nlp2cmd.validators.factory import build_transform_validator

    if run.dsl == "appspec":
        adapter = adapters.AppSpecAdapter(appspec_path=str(run.appspec) if run.appspec else None)
    else:
        adapter = {
            "sql": adapters.SQLAdapter,
            "docker": adapters.DockerAdapter,
            "kubernetes": adapters.KubernetesAdapter,
            "dql": adapters.DQLAdapter,
            "browser": adapters.BrowserAdapter,
        }.get(run.dsl, adapters.ShellAdapter)()

    nlp = NLP2CMD(adapter=adapter, validator=build_transform_validator(adapter.DSL_NAME))
    result = nlp.transform(run.query)
    return result.command, run.dsl, getattr(getattr(result, "plan", None), "intent", "unknown")


def _repair_with_llm(run: _Run, pipeline: Any) -> Any:
    try:
        from nlp2cmd.generation.llm_simple import LiteLLMClient

        return pipeline.process_with_llm_repair(
            run.query, llm_client=LiteLLMClient(), persist=True, max_repairs=1,
        )
    except Exception:
        return None


# ── Multi-step plans ─────────────────────────────────────────────────────


def _has_desktop_steps(plan: Any) -> bool:
    """Desktop plans run without Chromium, so they do not need Playwright."""
    try:
        actions = [str(getattr(step, "action", "")) for step in (getattr(plan, "steps", None) or [])]
    except Exception:
        return False
    return any(action.startswith("desktop_") or action == "open_firefox_tab" for action in actions)


def _run_action_plan(run: _Run, plan: Any, intent: str) -> None:
    if not run.only_output:
        from nlp2cmd.plan_execution.execution_record import build_planning_preview

        run.report(
            {
                "status": "multistep_plan_detected",
                "intent": intent,
                "planning": build_planning_preview(plan),
                "steps": [getattr(step, "action", "") for step in (getattr(plan, "steps", None) or [])],
            }
        )
    if not _has_desktop_steps(plan) and not _playwright_ready(run):
        return

    try:
        from nlp2cmd.pipeline_runner import PipelineRunner

        runner = PipelineRunner(headless=False)

        def execute() -> Any:
            return runner.execute_action_plan_dispatch(
                plan,
                dry_run=False,
                confirm=bool(run.auto_confirm),
                video_fmt=run.video_fmt,
                video_dir=None,  # Or use a default like "./recordings"
            )

        result = execute()
        if _repaired_by_doctor(run, result):
            run.report({"status": "doctor_retrying_multistep_plan"})
            result = execute()
        run.report(_plan_summary(result))
    except Exception as e:
        run.report({"status": "multistep_plan_failed", "error": str(e)})


def _plan_summary(result: Any) -> dict[str, Any]:
    summary = {
        "status": "multistep_plan_completed",
        "success": bool(result.success),
        "error": "" if result.success else str(result.error or ""),
    }
    for key in ("intract_gate", "execution_artifacts"):
        value = (result.data or {}).get(key)
        if value:
            summary[key] = value
    return summary


# ── SQL and shell ────────────────────────────────────────────────────────


def _show_sql(run: _Run, command: str) -> None:
    """Print SQL, which Run Mode does not execute."""
    if run.only_output:
        sql_text = (command or "").rstrip() + "\n"
        if sql_text.strip():
            sys.stdout.write(sql_text)
        sys.stderr.write("Run Mode executes shell commands; SQL is not executed automatically.\n")
        return
    _print_code(command, "sql")
    console.print("[yellow]SQL is not executed automatically. Use your database client.[/yellow]")


def _shell_runner(run: _Run) -> Any:
    runner_cls = ExecutionRunner
    if runner_cls is None:
        from nlp2cmd.execution import ExecutionRunner as runner_cls
    return runner_cls(
        console=console,
        auto_confirm=run.auto_confirm,
        max_retries=3,
        plain_output=run.only_output,
    )


def _run_in_shell(run: _Run, command: str) -> None:
    """Execute a shell command with recovery."""
    run.show_code(command)
    runner = _shell_runner(run)
    result = runner.run_with_recovery(command, run.query)
    if not result.success and result.error_context:
        _suggest_next_steps(run.query, command, result, runner)


# ── Browser ──────────────────────────────────────────────────────────────


def _names_output_file(query: str, patterns: list[str]) -> bool:
    known_extension = r"[\w._-]+\.(csv|txt|json|md|yaml|yml)"
    return any(re.search(pattern, query, flags=re.IGNORECASE) for pattern in [*patterns, known_extension])


def _query_features(query: str) -> dict[str, bool]:
    """Which kinds of browser work the query mentions."""
    loader = FormDataLoader()
    lowered = query.lower()

    def mentions(*groups: str) -> bool:
        return any(keyword in lowered for group in groups for keyword in loader.get_nlp_keywords(group))

    return {
        "has_typing": mentions("typing"),
        "has_clicking": mentions("clicking"),
        "has_form": mentions("form", "submit", "fill_form_phrases", "press_enter"),
        "has_extract_article": mentions("extract_article"),
        "has_extract_companies": mentions("extract_companies"),
        "has_save_to_file": mentions("save_to_file")
        or _names_output_file(query, loader.get_save_filename_patterns()),
    }


def _needs_browser(run: _Run, domain: str, intent: str) -> bool:
    """Decide between browser and shell; may switch browser automation on."""
    run.log("Step 4: Detecting browser command indicators")
    features = _query_features(run.query)
    run.log("Keyword detection results", {**features, "detected_domain": domain, "detected_intent": intent})

    is_browser_command = True
    interacts = any(value for name, value in features.items() if name != "has_save_to_file")
    if run.dsl == "browser":
        interacts = True
        run.log("DSL explicitly set to browser")
        run.execute_web = True
    elif run.dsl == "auto" and domain == "shell" and intent in ("open_url", "search_web"):
        run.log("Detected as shell browser command", {"has_typing": interacts})
        if interacts:
            _enable_browser(run, "detected_typing_clicking_or_form_action")
    elif run.dsl == "auto" and domain == "browser":
        run.log("Detected as browser domain command", {"has_typing": interacts})
        # Enable browser automation for ANY browser domain command when in run mode
        # This allows simple navigation (open URL) to use Playwright, not just xdg-open
        _enable_browser(
            run,
            "detected_browser_domain_and_form_or_typing_or_clicking"
            if interacts
            else "detected_browser_domain_in_run_mode",
        )
    else:
        is_browser_command = interacts = False

    run.log("Browser detection complete", {
        "is_browser_command": is_browser_command,
        "execute_web": run.execute_web,
        "detected_has_typing": interacts,
    })
    return is_browser_command and run.execute_web


def _enable_browser(run: _Run, reason: str) -> None:
    if not run.execute_web:
        run.report({"status": "browser_automation_auto_enabled", "reason": reason})
        run.execute_web = True


def _playwright_ready(run: _Run) -> bool:
    """Ensure that Playwright and its browsers are installed."""
    from nlp2cmd.utils.playwright_installer import ensure_playwright_installed

    if ensure_playwright_installed(console=console, auto_install=run.auto_install):
        return True
    run.report({"status": "browser_automation_skipped", "reason": "playwright_not_available"})
    return False


def _run_in_browser(run: _Run) -> None:
    """Execute the query with Playwright; open the URL instead if that fails."""
    run.say("\n[cyan]Using Playwright for browser automation...[/cyan]")
    run.report(
        {
            "status": "run_mode_flags",
            "auto_confirm": bool(run.auto_confirm),
            "no_submit": bool(run.no_submit),
            "execute_web": bool(run.execute_web),
        }
    )
    if _playwright_ready(run):
        try:
            ir = _plan_browser_action(run)
            if run.no_submit:
                _remove_submit_actions(run, ir)
            run.report(_action_summary(ir))
            result = _execute_browser_action(run, ir)
            if result is None:
                run.say("[yellow]Cancelled by user[/yellow]")
                return
            if result.success:
                run.report(
                    {
                        "status": "browser_automation_completed",
                        "success": True,
                        "duration_ms": float(result.duration_ms),
                    }
                )
                return
            run.report({"status": "browser_automation_failed", "error": str(result.error or "")})
        except Exception as e:
            run.report({"status": "playwright_error", "error": str(e)})
    _fallback_open_url_from_query(run.query)


def _plan_browser_action(run: _Run) -> Any:
    from nlp2cmd import NLP2CMD
    from nlp2cmd.adapters import BrowserAdapter
    from nlp2cmd.validators.factory import build_transform_validator

    run.log("Starting browser automation try block")
    adapter = BrowserAdapter()
    run.log("BrowserAdapter created successfully")
    nlp = NLP2CMD(adapter=adapter, validator=build_transform_validator(adapter.DSL_NAME))
    run.log("NLP2CMD created successfully")
    run.log("Transforming query to IR via BrowserAdapter")
    ir = nlp.transform_ir(run.query)
    run.log("BrowserAdapter transformation result", {
        "action_id": getattr(ir, "action_id", None),
        "dsl_kind": getattr(ir, "dsl_kind", None),
        "dsl_preview": str(getattr(ir, "dsl", "")[:200]),
        "confidence": getattr(ir, "confidence", 0),
    })
    return ir


def _is_submit_action(action: dict[str, Any]) -> bool:
    name = str(action.get("action") or "")
    return name == "submit" or (name == "press" and str(action.get("key") or "") in {"Enter", "Return"})


def _remove_submit_actions(run: _Run, ir: Any) -> None:
    """Apply --no-submit to the planned DOM actions."""
    dsl = getattr(ir, "dsl", None)
    try:
        payload = json.loads(dsl or "")
    except Exception as e:
        payload = None
        run.report(
            {
                "status": "no_submit_json_loads_error",
                "error": str(e),
                "error_type": type(e).__name__,
            }
        )
    if payload is None:
        run.report(
            {
                "status": "no_submit_parse_failed",
                "dsl_type": type(dsl).__name__,
                "dsl_preview": str(dsl)[:300] if dsl is not None else "",
            }
        )
    if not isinstance(payload, dict):
        return

    actions = payload.get("actions")
    has_actions = isinstance(actions, list)
    is_dom_payload = payload.get("dsl") == "dom_dql.v1" or has_actions
    run.report(
        {
            "status": "no_submit_payload_info",
            "dsl": payload.get("dsl"),
            "is_dom_payload": is_dom_payload,
            "actions_type": type(actions).__name__,
            "actions_len": len(actions) if has_actions else None,
        }
    )
    if not is_dom_payload:
        run.report({"status": "no_submit_payload_not_dom", "dsl": payload.get("dsl"), "has_actions": False})
    if not has_actions:
        return

    kept = [action for action in actions if isinstance(action, dict) and not _is_submit_action(action)]
    payload["actions"] = kept
    ir.dsl = json.dumps(payload, ensure_ascii=False)
    run.report(
        {
            "status": "no_submit_filtered_actions",
            "actions_count": len(kept),
            "actions": [action.get("action") for action in kept],
        }
    )


def _action_summary(ir: Any) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "status": "actions",
        "action_id": getattr(ir, "action_id", ""),
        "dsl_kind": getattr(ir, "dsl_kind", ""),
        "confidence": getattr(ir, "confidence", 0.0),
        "explanation": getattr(ir, "explanation", ""),
    }
    try:
        payload = json.loads(getattr(ir, "dsl", "") or "")
    except Exception:
        return summary
    if isinstance(payload, dict):
        if isinstance(payload.get("url"), str):
            summary["url"] = payload["url"]
        actions = payload.get("actions")
        if isinstance(actions, list):
            summary["actions_count"] = len(actions)
            summary["actions"] = [a.get("action") for a in actions if isinstance(a, dict)]
    return summary


def _requires_confirmation(result: Any) -> bool:
    return bool(not result.success and isinstance(result.data, dict) and result.data.get("requires_confirmation"))


def _repaired_by_doctor(run: _Run, result: Any) -> bool:
    """Run the doctor after a failure if --auto-repair is on."""
    return not result.success and run.auto_repair and _run_doctor_fallback(only_output=run.only_output)


def _execute_browser_action(run: _Run, ir: Any) -> Any:
    """Return the runner result, or None if the user did not confirm the action."""
    from nlp2cmd.pipeline_runner import PipelineRunner

    video = {"video_fmt": run.video_fmt, "video_dir": "./recordings"}
    # A browser window is needed to record video.
    runner = PipelineRunner(headless=not bool(run.video_fmt), **video)
    result = runner.run(ir, dry_run=False, confirm=run.auto_confirm, **video)
    if _requires_confirmation(result):
        if not _confirm_browser_action(run, result.data):
            return None
        result = runner.run(ir, dry_run=False, confirm=True)
    if _repaired_by_doctor(run, result):
        run.report({"status": "doctor_retrying_browser_automation"})
        result = runner.run(ir, dry_run=False, confirm=run.auto_confirm, **video)
    return result


# Prompts with a default after one second, and the full question after Enter.
_CONFIRM_PROMPTS = {
    "submit": (
        "\n[yellow]This action will submit a form. Proceed? (auto-N in 1s; Enter=choose):[/yellow] ",
        "\n[yellow]This action will submit a form. Proceed? [[y/N/a(always)]]:[/yellow] ",
    ),
    "press_enter": (
        "\n[yellow]Press Enter action. Proceed? (auto-N in 1s; Enter=choose):[/yellow] ",
        "\n[yellow]Press Enter action. Proceed? [[y/N/a(always)]]:[/yellow] ",
    ),
}
_OTHER_CONFIRM_PROMPTS = (
    "\n[yellow]Confirm action? (auto-N in 1s):[/yellow] ",
    "\n[yellow]Confirm action? [[y/N]]:[/yellow] ",
)


def _confirm_browser_action(run: _Run, data: dict[str, Any]) -> bool:
    """Ask before a form is sent, unless the site or the run is already approved."""
    reason = str(data.get("confirmation_reason") or "unknown")
    url = str(data.get("url") or "")
    loader = FormDataLoader(site=url) if url else FormDataLoader()
    can_remember = reason in _CONFIRM_PROMPTS
    if (can_remember and loader.get_site_approval(reason)) or run.auto_confirm:
        return True

    timed_prompt, full_prompt = _CONFIRM_PROMPTS.get(reason, _OTHER_CONFIRM_PROMPTS)
    answer = _timed_default_no(timed_prompt=timed_prompt, full_prompt=full_prompt)
    if can_remember and answer in {"a", "always"}:
        loader.set_site_approval(reason, True)
        return True
    return answer in {"y", "yes", "tak"}


def _handle_run_query(
    query: str,
    *,
    dsl: str,
    appspec: Optional[Path],
    auto_confirm: bool,
    no_submit: bool,
    execute_web: bool,
    auto_install: bool,
    auto_repair: bool,
    only_output: bool = False,
    verbose: bool = False,
    video_fmt: Optional[str] = None,
    video_duration: int = 3,
    **_ignored_kwargs,
) -> None:
    handle_run_mode(
        query,
        dsl=dsl,
        appspec=appspec,
        auto_confirm=auto_confirm,
        no_submit=no_submit,
        execute_web=execute_web,
        auto_install=auto_install,
        auto_repair=auto_repair,
        only_output=only_output,
        verbose=verbose,
        video_fmt=video_fmt,
        video_duration=video_duration,
    )
    return


def _suggest_next_steps(
    original_query: str,
    command: str,
    result,
    runner,
):
    """Suggest next steps based on error context."""
    error = (result.stderr or result.stdout or "").lower()
    
    suggestions = []
    
    if "command not found" in error:
        cmd_parts = command.split()
        if cmd_parts:
            tool = cmd_parts[0]
            suggestions.append(f"Install missing tool: {tool}")
            suggestions.append("Check if the tool is in your PATH")
    
    if "permission denied" in error:
        suggestions.append(f"Try with sudo: sudo {command}")
    
    if "connection refused" in error or "could not connect" in error:
        suggestions.append("Check if the target service is running")
        suggestions.append("Verify the hostname/port is correct")
    
    if "no such file" in error:
        suggestions.append("Verify the file/directory path exists")
    
    if "playwright" in error:
        suggestions.append("Install Playwright: pip install playwright && playwright install")
    
    if suggestions:
        console.print("\n[yellow]💡 Suggestions:[/yellow]")
        for i, s in enumerate(suggestions, 1):
            console.print(f"  {i}. {s}")
        
        console.print("\n[cyan]Would you like to try another command? [y/N]:[/cyan] ", end="")
        response = console.input().strip().lower()
        
        if response in ("y", "yes", "tak"):
            new_query = console.input("[bold green]Enter new query or command: [/bold green]").strip()
            if new_query:
                if new_query.startswith("!"):
                    # Direct command execution
                    runner.run_with_recovery(new_query[1:].strip(), original_query)
                else:
                    # Generate new command from query
                    from nlp2cmd.generation.pipeline import RuleBasedPipeline
                    pipeline = RuleBasedPipeline()
                    new_result = pipeline.process(new_query)
                    if new_result.success:
                        runner.run_with_recovery(new_result.command, new_query)
                    else:
                        console.print(f"[red]Could not generate command from: {new_query}[/red]")
