from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from rich.console import Console

from nlp2cmd.pipeline_runner_utils import (
    _debug,
    _DEBUG,
    _with_epipe_retry,
    _field_attrs,
    _is_junk_field,
    _is_contact_relevant_field,
    _looks_like_comment_form,
    _filter_form_fields,
    _MarkdownConsoleWrapper,
    ShellExecutionPolicy,
    RunnerResult,
    get_timestamp,
    ensure_dir,
    ask_for_screenshot,
    take_screenshot,
    VideoRecorder,
    ask_for_video_recording,
)
from nlp2cmd.utils.yaml_compat import yaml

from nlp2cmd.adapters.base import SafetyPolicy


class ShellExecutionMixin:
    """Shell command execution methods for PipelineRunner."""

    _MAX_DISCOVERY_ATTEMPTS = 3

    def _run_shell(
        self,
        command: str,
        *,
        cwd: Optional[str],
        timeout_s: float,
        dry_run: bool,
        confirm: bool,
        use_resource_discovery: bool = True,
    ) -> RunnerResult:
        """
        Execute shell command with optional resource discovery on failure.
        
        When a command fails due to missing files/directories and
        use_resource_discovery is True, automatically attempts to discover
        and use alternative paths.
        """
        admitted = self._admit_shell_command(str(command or "").strip(), confirm)
        if isinstance(admitted, RunnerResult):
            return admitted
        if dry_run:
            return RunnerResult(success=True, kind="shell", data={"argv": admitted, "dry_run": True})

        discovery = self._shell_resource_discovery() if use_resource_discovery else None
        current_argv = admitted
        attempts = 0
        while True:
            cp = subprocess.run(
                current_argv,
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=timeout_s,
                check=False,
            )
            if cp.returncode == 0 or discovery is None or attempts >= self._MAX_DISCOVERY_ATTEMPTS:
                return self._shell_result(current_argv, cp)
            recovered = self._recover_shell_argv(discovery, current_argv, cp, attempts)
            if recovered is None:
                return self._shell_result(current_argv, cp)
            current_argv = recovered
            attempts += 1

    def _admit_shell_command(self, cmd: str, confirm: bool) -> RunnerResult | list[str]:
        """Return the argv to run, or the RunnerResult that rejects the command."""
        if not cmd:
            return RunnerResult(success=False, kind="shell", error="Empty command")

        checks = []
        if self.safety_policy is not None:
            checks.append(self._check_against_safety_policy(cmd, self.safety_policy))
        parsed = self._parse_shell_command(cmd)
        checks.append(parsed)
        for check in checks:
            if not check["allowed"]:
                return RunnerResult(success=False, kind="shell", error=str(check.get("reason") or "Blocked"))
            if check.get("requires_confirmation") and not confirm:
                return RunnerResult(
                    success=False,
                    kind="shell",
                    error="Command requires confirmation",
                    data={"requires_confirmation": True},
                )

        argv = parsed.get("argv")
        if not isinstance(argv, list) or not argv:
            return RunnerResult(success=False, kind="shell", error="Failed to parse command")
        return argv

    @staticmethod
    def _shell_resource_discovery():
        try:
            from nlp2cmd.exploration.resource_discovery import get_resource_discovery_manager
            return get_resource_discovery_manager()
        except Exception:
            return None

    @staticmethod
    def _recover_shell_argv(discovery, argv: list[str], cp, attempts: int) -> list[str] | None:
        """Ask resource discovery for a replacement command; None when it has none."""
        recovered, new_command = discovery.handle_execution_failure(
            " ".join(argv),
            cp.stderr or "",
            attempts,
        )
        if not (recovered and new_command):
            return None
        try:
            return shlex.split(new_command)
        except Exception:
            return None

    @staticmethod
    def _shell_result(argv: list[str], cp) -> RunnerResult:
        success = cp.returncode == 0
        return RunnerResult(
            success=success,
            kind="shell",
            data={
                "argv": argv,
                "returncode": cp.returncode,
                "stdout": cp.stdout,
                "stderr": cp.stderr,
            },
            error=None if success else (cp.stderr.strip() or f"returncode={cp.returncode}"),
        )

    def _parse_shell_command(self, command: str) -> dict[str, Any]:
        cmd = command.strip()
        cmd_lower = cmd.lower()

        if not self.shell_policy.allow_sudo and re.search(r"(^|\s)sudo(\s|$)", cmd_lower):
            return {"allowed": False, "reason": "sudo is not allowed"}

        if not self.shell_policy.allow_pipes and any(op in cmd for op in ["|", ";", "&&", "||", ">", "<"]):
            return {"allowed": False, "reason": "Pipes/redirects/chaining are not allowed"}

        if any(x in cmd for x in ["$(`", "`", "$(", "${"]):
            return {"allowed": False, "reason": "Shell expansions are not allowed"}

        for pat in self.shell_policy.blocked_regex:
            if re.search(pat, cmd_lower):
                return {"allowed": False, "reason": f"Command blocked by pattern: {pat}"}

        requires = any(re.search(p, cmd_lower) for p in self.shell_policy.require_confirm_regex)

        try:
            argv = shlex.split(cmd)
        except Exception:
            argv = cmd.split()

        if not argv:
            return {"allowed": False, "reason": "Empty command"}

        base = argv[0]
        if self.shell_policy.allowlist and base not in self.shell_policy.allowlist:
            return {"allowed": False, "reason": f"Command not in allowlist: {base}"}

        return {"allowed": True, "argv": argv, "requires_confirmation": requires}

    @staticmethod
    def _check_against_safety_policy(command: str, policy: SafetyPolicy) -> dict[str, Any]:
        cmd_lower = (command or "").lower()

        if not policy.enabled:
            return {"allowed": True, "requires_confirmation": False}

        for pattern in policy.blocked_patterns:
            if str(pattern).lower() in cmd_lower:
                return {"allowed": False, "reason": f"Blocked pattern: {pattern}", "requires_confirmation": False}

        requires = False
        for pattern in policy.require_confirmation_for:
            if str(pattern).lower() in cmd_lower:
                requires = True
                break

        return {"allowed": True, "requires_confirmation": requires}

