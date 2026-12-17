"""Characterization tests for ShellExecutionMixin._run_shell (STARTER-010)."""
from __future__ import annotations

import sys

import pytest

from nlp2cmd.adapters.base import SafetyPolicy
from nlp2cmd.exploration import resource_discovery
from nlp2cmd.pipeline_runner import PipelineRunner

PY = sys.executable


class _Discovery:
    """Fake resource-discovery manager that rewrites failing commands."""

    def __init__(self, replacements):
        self.replacements = list(replacements)
        self.calls = []

    def handle_execution_failure(self, command, error_output, attempt_count):
        self.calls.append((command, attempt_count))
        if self.replacements:
            return True, self.replacements.pop(0)
        return False, None


@pytest.fixture
def script(tmp_path):
    """Return a command that runs a Python script printing OUT and exiting with EXIT."""

    def make(name, *, out="", exit_message=None, code=0):
        path = tmp_path / f"{name}.py"
        lines = ["import sys", f"print({out!r})" if out else ""]
        if exit_message is not None:
            lines.append(f"sys.exit({exit_message!r})")
        elif code:
            lines.append(f"sys.exit({code})")
        path.write_text("\n".join(lines) + "\n")
        return f"{PY} {path}"

    return make


@pytest.fixture
def runner():
    return PipelineRunner(headless=True)


def _run(runner, command, **kwargs):
    options = {"cwd": None, "timeout_s": 30, "dry_run": False, "confirm": False}
    options.update(kwargs)
    return runner._run_shell(command, **options)


@pytest.fixture
def discovery(monkeypatch):
    def install(*replacements):
        fake = _Discovery(replacements)
        monkeypatch.setattr(resource_discovery, "get_resource_discovery_manager", lambda: fake)
        return fake

    return install


def test_empty_command_fails(runner):
    result = _run(runner, "   ")
    assert (result.success, result.kind, result.error) == (False, "shell", "Empty command")


def test_shell_expansion_is_blocked(runner):
    result = _run(runner, "echo $(whoami)")
    assert not result.success
    assert result.error == "Shell expansions are not allowed"


def test_safety_policy_block_and_confirmation(runner):
    runner.safety_policy = SafetyPolicy(blocked_patterns=["shutdown"])
    blocked = _run(runner, "shutdown now")
    assert not blocked.success
    assert blocked.error == "Blocked pattern: shutdown"

    runner.safety_policy = SafetyPolicy(require_confirmation_for=["rm"])
    pending = _run(runner, "rm missing-file")
    assert not pending.success
    assert pending.error == "Command requires confirmation"
    assert pending.data == {"requires_confirmation": True}


def test_shell_policy_confirmation(runner):
    runner.shell_policy.require_confirm_regex = [r"^echo\b"]
    pending = _run(runner, "echo hi")
    assert pending.error == "Command requires confirmation"
    assert pending.data == {"requires_confirmation": True}
    assert _run(runner, "echo hi", confirm=True).success


def test_dry_run_returns_argv_without_executing(runner):
    result = _run(runner, "echo hi there", dry_run=True)
    assert result.success
    assert result.data == {"argv": ["echo", "hi", "there"], "dry_run": True}


def test_success_reports_output(runner, discovery, script):
    fake = discovery()
    result = _run(runner, script("ok", out="42"))
    assert result.success
    assert result.data["returncode"] == 0
    assert result.data["stdout"].strip() == "42"
    assert fake.calls == []


def test_failure_without_recovery_reports_stderr(runner, discovery, script):
    fake = discovery()
    result = _run(runner, script("bad", exit_message="bad"))
    assert not result.success
    assert result.data["returncode"] == 1
    assert result.error == "bad"
    assert len(fake.calls) == 1


def test_failure_without_stderr_reports_returncode(runner, script):
    result = _run(runner, script("three", code=3), use_resource_discovery=False)
    assert result.error == "returncode=3"


def test_recovery_retries_with_discovered_command(runner, discovery, script):
    recovered = script("recovered", out="recovered")
    fake = discovery(recovered)
    result = _run(runner, script("missing", exit_message="missing"))
    assert result.success
    assert result.data["stdout"].strip() == "recovered"
    assert result.data["argv"] == recovered.split()
    assert [attempt for _, attempt in fake.calls] == [0]


def test_recovery_stops_after_three_attempts(runner, discovery, script):
    failing = script("still", exit_message="still")
    fake = discovery(failing, failing, failing, failing)
    result = _run(runner, failing)
    assert not result.success
    assert result.error == "still"
    assert [attempt for _, attempt in fake.calls] == [0, 1, 2]


def test_discovery_can_be_disabled(runner, discovery, script):
    fake = discovery(script("never", out="never"))
    result = _run(runner, script("x", exit_message="x"), use_resource_discovery=False)
    assert not result.success
    assert fake.calls == []
