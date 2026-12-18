from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Optional

from rich.console import Console

from nlp2cmd.pipeline_runner_utils import (
    _debug,
    RunnerResult,
)


# Import new step handlers for modular dispatch
from nlp2cmd.step_handlers import StepDispatcher

# Import new plan execution components
from nlp2cmd.plan_execution import PlanExecutor
from nlp2cmd.plan_execution.replacement_steps import sanitize_replacement_steps


# Maximum total steps allowed in a plan (including fallback-injected steps)
_MAX_PLAN_STEPS = int(os.environ.get("NLP2CMD_MAX_PLAN_STEPS", "30"))
# Maximum number of fallback injections per plan execution
_MAX_FALLBACK_INJECTIONS = int(os.environ.get("NLP2CMD_MAX_FALLBACK_INJECTIONS", "3"))
# Default prompt timeout in seconds (0 = no timeout)
_PROMPT_TIMEOUT = int(os.environ.get("NLP2CMD_PROMPT_TIMEOUT", "60"))


class PlanExecutionMixin:
    """Multi-step ActionPlan execution methods for PipelineRunner."""

    @staticmethod
    def _sanitize_replacement_steps(
        steps: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Drop invalid injected steps (mostly from LLM) to keep execution safe.

        This is not a security boundary; it is a robustness filter.
        """
        return sanitize_replacement_steps(steps)

    # ═══ Multi-Step ActionPlan Execution ═════════════════════════════════

    def execute_action_plan(
        self,
        plan,
        *,
        dry_run: bool = False,
        video_fmt: Optional[str] = None,
        video_dir: Optional[str] = None,
        confirm: bool = False,
    ) -> RunnerResult:
        """Execute an ActionPlan step by step.

        PlanExecutor handles browser setup, validation, fallback, and retry.

        Args:
            plan: ActionPlan instance with steps to execute
            dry_run: If True, only show the plan without executing
            video_fmt: Video format for recording
            video_dir: Directory for video recordings
            confirm: If True, user has confirmed execution

        Returns:
            RunnerResult with execution status and data
        """
        executor = PlanExecutor(
            headless=self.headless,
            execute_step_fn=self._execute_plan_step,
            resolve_variables_fn=self._resolve_plan_variables,
            desktop_step_fn=self._execute_desktop_plan_step,
        )
        return executor.execute(
            plan=plan,
            dry_run=dry_run,
            video_fmt=video_fmt or self.video_fmt,
            video_dir=video_dir or self.video_dir,
            confirm=confirm,
        )

    # The CLI uses this name.
    execute_action_plan_dispatch = execute_action_plan

    def _execute_plan_step(self, page, context, step, variables: dict) -> Optional[str]:
        """Execute a single ActionPlan step. Returns extracted value or None."""
        params = self._resolve_plan_variables(step.params or {}, variables)
        action = step.action

        console = Console()
        _debug(f"_execute_plan_step called with action={action}")

        if StepDispatcher.has_handler(action):
            try:
                return StepDispatcher.dispatch(
                    action=action,
                    page=page,
                    context=context,
                    params=params,
                    variables=variables,
                    console=console,
                )
            except Exception as e:
                _debug(f"Dispatcher failed for {action}: {e}")
                raise

        return None

    def _execute_plan_step_dispatch(
        self,
        page,
        context,
        step,
        variables: dict,
    ) -> Optional[str]:
        """Execute a step using the new modular dispatcher (v2).
        
        This method uses the StepDispatcher to route actions to modular handlers.
        Falls back to legacy _execute_plan_step if no handler is registered.
        
        Args:
            page: Playwright page
            context: Playwright browser context
            step: ActionStep with action and params
            variables: Variables dict from previous steps
            
        Returns:
            Result value or None
        """
        from rich.console import Console
        console = Console()
        
        action = step.action
        params = self._resolve_plan_variables(step.params or {}, variables)
        
        # Try new dispatcher first
        if StepDispatcher.has_handler(action):
            try:
                result = StepDispatcher.dispatch(
                    action=action,
                    page=page,
                    context=context,
                    params=params,
                    variables=variables,
                    console=console,
                )
                return result
            except Exception as e:
                _debug(f"Dispatcher error for {action}: {e}")
                raise
        
        # Fallback to legacy method
        return self._execute_plan_step(page, context, step, variables)

    @staticmethod
    def _resolve_plan_variables(params: dict, variables: dict) -> dict:
        """Replace $variable references with values from prior steps."""
        resolved = {}
        for k, v in params.items():
            if isinstance(v, str) and v.startswith("$"):
                resolved[k] = variables.get(v[1:], v)
            else:
                resolved[k] = v
        return resolved

    def _do_verify_env(self, console, var_name: str, file_path: str, variables: dict) -> str:
        """Verify that an env var was saved to .env and is accessible.

        Returns a status string: 'verified', 'file_missing', 'var_missing', 'error'.
        """
        env_path = Path(file_path).resolve()
        _debug(f"verify_env: checking {var_name} in {env_path}")

        results = []

        # 1. Check .env file exists and contains the variable
        if env_path.exists():
            try:
                content = env_path.read_text()
                if f"{var_name}=" in content:
                    # Extract value (handle quoted and unquoted)
                    match = re.search(rf'{re.escape(var_name)}="?([^"\n]*)"?', content)
                    val_preview = ""
                    if match:
                        val = match.group(1)
                        val_preview = f"{val[:8]}...{val[-4:]}" if len(val) > 16 else f"{len(val)} chars"
                    console.print(f"  [green]✓[/green] Plik {env_path}: {var_name} znaleziony ({val_preview})")
                    results.append("file_ok")
                else:
                    console.print(f"  [red]✗[/red] Plik {env_path}: {var_name} NIE znaleziony!")
                    results.append("var_missing")
            except Exception as e:
                console.print(f"  [red]✗[/red] Błąd odczytu {env_path}: {e}")
                results.append("error")
        else:
            console.print(f"  [red]✗[/red] Plik {env_path} nie istnieje!")
            results.append("file_missing")

        # 2. Check os.environ
        env_val = os.environ.get(var_name)
        if env_val:
            console.print(f"  [green]✓[/green] os.environ[{var_name}]: ustawiony ({len(env_val)} znaków)")
            results.append("env_ok")
        else:
            console.print(f"  [yellow]![/yellow] os.environ[{var_name}]: nie ustawiony (wymaga: source {file_path})")
            results.append("env_missing")

        # 3. Check variables dict (pipeline internal)
        api_key_val = variables.get("api_key", "")
        if api_key_val:
            _debug(f"verify_env: pipeline variable 'api_key' has {len(api_key_val)} chars")
        else:
            _debug("verify_env: pipeline variable 'api_key' is empty")

        # 4. Final summary
        if "file_ok" in results:
            console.print(f"\n  [bold green]✅ WERYFIKACJA POZYTYWNA[/bold green]: {var_name} zapisany w {file_path}")
            console.print(f"  [dim]   Aby załadować w bieżącej sesji: source {file_path}[/dim]")
            console.print(f"  [dim]   Aby sprawdzić: echo ${var_name}[/dim]")
            return "verified"
        else:
            console.print(f"\n  [bold red]❌ WERYFIKACJA NEGATYWNA[/bold red]: {var_name} nie został zapisany!")
            console.print(f"  [dim]   Status: {', '.join(results)}[/dim]")
            return "failed"

    def _llm_suggest_article_selectors(self, page) -> Optional[dict[str, list[str]]]:
        try:
            import litellm
            from litellm import completion
        except Exception:
            return None

        model = (
            os.environ.get("LITELLM_MODEL")
            or os.environ.get("NLP2CMD_LLM_MODEL")
            or "ollama/qwen2.5-coder:7b"
        )
        api_base = (
            os.environ.get("LITELLM_API_BASE")
            or os.environ.get("NLP2CMD_LLM_API_BASE")
            or "http://localhost:11434"
        )
        api_key = os.environ.get("LITELLM_API_KEY") or os.environ.get("NLP2CMD_LLM_API_KEY") or ""
        temperature = float(os.environ.get("LITELLM_TEMPERATURE") or os.environ.get("NLP2CMD_LLM_TEMPERATURE") or "0.1")
        max_tokens = int(os.environ.get("LITELLM_MAX_TOKENS") or os.environ.get("NLP2CMD_LLM_MAX_TOKENS") or "512")
        timeout = float(os.environ.get("LITELLM_TIMEOUT") or os.environ.get("NLP2CMD_LLM_TIMEOUT") or "30")

        litellm.api_base = api_base
        if api_key:
            litellm.api_key = api_key
        litellm.timeout = timeout

        try:
            html = page.content()
        except Exception:
            html = ""
        links = self._collect_page_links_for_llm(page, limit=40)

        html_short = html[:24000] if isinstance(html, str) else ""
        links_json = json.dumps(links[:40], ensure_ascii=False)

        system = (
            "Jesteś ekspertem od selektorów CSS i ekstrakcji artykułów. "
            "Dostajesz HTML strony oraz listę linków. "
            "Masz zwrócić TYLKO JSON z propozycją selektorów."
        )
        user = (
            "Zaproponuj selektory CSS do: (1) znalezienia linku do artykułu na stronie głównej oraz "
            "(2) wyciągnięcia treści artykułu na stronie artykułu.\n\n"
            "Wymagany format JSON:\n"
            "{\n"
            "  \"article_link_selectors\": [\"...\"],\n"
            "  \"article_content_selectors\": [\"...\"]\n"
            "}\n\n"
            "Zasady:\n"
            "- Tylko JSON, bez markdown i bez komentarzy\n"
            "- Selektory mają być możliwie specyficzne, ale stabilne\n"
            "- Jeśli nie masz pewności, zwróć 2-5 propozycji na listę\n\n"
            f"LINKS_JSON:\n{links_json}\n\n"
            f"HTML_SNIPPET:\n{html_short}"
        )

        try:
            resp = completion(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = str(resp.choices[0].message["content"])
        except Exception:
            return None

        parsed = self._extract_json_from_llm_response(content)
        if not parsed:
            return None
        normalized = self._normalize_llm_article_selector_payload(parsed)
        if not normalized.get("article_link_selectors") and not normalized.get("article_content_selectors"):
            return None
        return normalized
