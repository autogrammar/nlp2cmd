"""Filter for plan steps proposed by the fallback engine."""

from __future__ import annotations

from typing import Any

from nlp2cmd.pipeline_runner_utils import _debug


def sanitize_replacement_steps(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Drop invalid injected steps (mostly from LLM) to keep execution safe.

    This is not a security boundary; it is a robustness filter.
    """
    sanitized: list[dict[str, Any]] = []
    for step in steps or []:
        if not isinstance(step, dict):
            continue
        action = str(step.get("action") or "").strip()
        if not action:
            continue
        params = step.get("params", {})
        if not isinstance(params, dict):
            params = {}

        if action in {"save_env", "verify_env"}:
            var_name = str(params.get("var_name") or "").strip()
            if not var_name or var_name.upper() in {"UNKNOWN", "UNKNOWN_KEY"}:
                _debug(f"sanitize: dropping invalid {action} step (var_name={var_name!r})")
                continue

        optional = {key: step[key] for key in ("description", "store_as") if step.get(key)}
        sanitized.append({"action": action, "params": params, **optional})
    return sanitized
