"""Tests for post-execution stdout validation."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from nlp2cmd.post_execution.checker import (
    PostCheckViolation,
    _check_output,
    check_plan_outputs,
    check_step_output,
    infer_post_check_spec,
    post_check_enabled,
)
from pact_ir import ExecutionPlanIR, IntentIR, PlanStep, TargetKind


def _find_step() -> PlanStep:
    return PlanStep(
        id="s1",
        action="shell_find",
        target_kind=TargetKind.SHELL,
        params={"path": "src", "name": "*.py"},
        dsl='find src -name "*.py"',
    )


def test_infer_post_check_spec_for_shell_find() -> None:
    spec = infer_post_check_spec(_find_step())
    assert spec["returncode"] == 0
    assert spec["line_regex"] == r"\.py$"


def test_check_step_output_passes_matching_lines() -> None:
    result = check_step_output(
        _find_step(),
        stdout="src/foo.py\nsrc/bar.py\n",
        returncode=0,
    )
    assert result.passed


def test_check_step_output_fails_wrong_extension() -> None:
    result = check_step_output(
        _find_step(),
        stdout="src/foo.txt\n",
        returncode=0,
    )
    assert not result.passed
    assert result.violations


def test_explicit_metadata_post_check() -> None:
    step = PlanStep(
        id="s1",
        action="custom",
        target_kind=TargetKind.SHELL,
        metadata={"post_check": {"min_lines": 2, "returncode": 0}},
        dsl="echo a; echo b",
    )
    ok = check_step_output(step, stdout="a\nb\n", returncode=0)
    assert ok.passed
    bad = check_step_output(step, stdout="a\n", returncode=0)
    assert not bad.passed


def test_check_plan_outputs_with_execution_metadata() -> None:
    intent = IntentIR(query="q", intent="find", target_kind=TargetKind.SHELL, confidence=0.9)
    plan = ExecutionPlanIR.from_intent(intent, steps=[_find_step()], source="rule_shell")
    execution = SimpleNamespace(
        success=True,
        markdown="",
        stdout="src/a.py\n",
        metadata={
            "steps": [
                {
                    "step": "s1",
                    "success": True,
                    "stdout": "src/a.py\n",
                    "stderr": "",
                    "metadata": {"returncode": 0},
                }
            ]
        },
    )
    payload = check_plan_outputs(plan, intent, execution)
    assert payload["passed"] is True
    assert payload["steps"][0]["passed"] is True


def test_post_check_violation_raises_in_strict_mode(monkeypatch) -> None:
    monkeypatch.setenv("NLP2CMD_POST_CHECK_STRICT", "1")
    intent = IntentIR(query="q", intent="find", target_kind=TargetKind.SHELL, confidence=0.9)
    plan = ExecutionPlanIR.from_intent(intent, steps=[_find_step()], source="rule_shell")
    execution = SimpleNamespace(
        success=True,
        markdown="",
        stdout="src/a.txt\n",
        metadata={
            "steps": [
                {
                    "step": "s1",
                    "success": True,
                    "stdout": "src/a.txt\n",
                    "stderr": "",
                    "metadata": {"returncode": 0},
                }
            ]
        },
    )
    with pytest.raises(PostCheckViolation):
        check_plan_outputs(plan, intent, execution)


def test_post_check_enabled_env(monkeypatch) -> None:
    assert not post_check_enabled()
    monkeypatch.setenv("NLP2CMD_POST_CHECK", "1")
    assert post_check_enabled()


def _check(
    spec: dict[str, object],
    *,
    stdout: str = "",
    stderr: str = "",
    returncode: int | None = 0,
) -> tuple[list[str], list[str]]:
    return _check_output(
        spec=spec, stdout=stdout, stderr=stderr, returncode=returncode
    )


def test_check_output_empty_spec_skips_all_checks() -> None:
    assert _check({}) == ([], [])
    assert _check({}, stdout="", returncode=7) == ([], [])


def test_check_output_returncode_cases() -> None:
    assert _check({"returncode": 0}, returncode=1) == (
        ["returncode 1 != expected 0"],
        [],
    )
    assert _check({"returncode": 0}, returncode=0) == ([], [])
    assert _check({"returncode": 0}, returncode=None) == ([], [])
    assert _check({"returncode": None}, returncode=1) == ([], [])
    assert _check({}, returncode=1) == ([], [])


def test_check_output_line_bounds_ignore_blank_lines() -> None:
    stdout = "first\n\n  \nsecond\n"
    assert _check({"min_lines": 2}, stdout=stdout) == ([], [])
    assert _check({"min_lines": "2"}, stdout=stdout) == ([], [])
    assert _check({"min_lines": 3}, stdout=stdout) == (
        ["stdout line count 2 < min_lines 3"],
        [],
    )
    assert _check({"max_lines": 2}, stdout=stdout) == ([], [])
    assert _check({"max_lines": 1}, stdout=stdout) == (
        ["stdout line count 2 > max_lines 1"],
        [],
    )


def test_check_output_line_regex_cases() -> None:
    assert _check({"line_regex": r"^ok"}, stdout="no\nok line\n") == ([], [])
    assert _check({"line_regex": r"^ok"}, stdout="nope\n") == (
        ["no stdout line matches regex '^ok'"],
        [],
    )
    assert _check({"line_regex": r"^ok"}, stdout="\n  \n") == ([], [])
    assert _check({"line_regex": ""}, stdout="anything") == ([], [])


def test_check_output_contains_cases() -> None:
    assert _check({"contains": ["foo", "bar"]}, stdout="foo bar") == ([], [])
    assert _check({"contains": ["foo", "bar"]}, stdout="foo") == (
        ["stdout missing required substring 'bar'"],
        [],
    )
    assert _check({"contains": ["", "x"]}, stdout="x") == ([], [])
    assert _check({"contains": None}, stdout="x") == ([], [])


def test_check_output_contains_any_cases() -> None:
    assert _check({"contains_any": ["alpha", "beta"]}, stdout="xx beta") == ([], [])
    assert _check({"contains_any": ["alpha", "beta"]}, stdout="xx") == (
        ["stdout missing any of ['alpha', 'beta']"],
        [],
    )
    assert _check({"contains_any": []}, stdout="xx") == ([], [])
    assert _check({"contains_any": [""]}, stdout="xx") == (
        ["stdout missing any of ['']"],
        [],
    )


def test_check_output_not_contains_checks_stdout_and_stderr() -> None:
    spec = {"not_contains": ["bad", "", None]}
    assert _check(spec, stdout="good", stderr="good") == ([], [])
    assert _check(spec, stdout="bad", stderr="good") == (
        ["stdout contains forbidden substring 'bad'"],
        [],
    )
    assert _check(spec, stdout="good", stderr="bad") == (
        ["stderr contains forbidden substring 'bad'"],
        [],
    )
    assert _check(spec, stdout="bad", stderr="bad") == (
        [
            "stdout contains forbidden substring 'bad'",
            "stderr contains forbidden substring 'bad'",
        ],
        [],
    )


def test_check_output_warn_if_missing_cases() -> None:
    assert _check({"warn_if_missing": ["optional"]}, stdout="present") == (
        [],
        ["stdout missing optional substring 'optional'"],
    )
    assert _check({"warn_if_missing": ["present"]}, stdout="present") == ([], [])
    assert _check({"warn_if_missing": ["", None]}, stdout="x") == ([], [])


def test_check_output_non_empty_cases() -> None:
    assert _check({"non_empty": True}, stdout=" \n\t") == (["stdout is empty"], [])
    assert _check({"non_empty": True}, stdout="content") == ([], [])
    assert _check({"non_empty": False}, stdout="") == ([], [])


def test_check_output_reports_violations_in_stable_order() -> None:
    spec = {
        "returncode": 0,
        "min_lines": 2,
        "max_lines": 3,
        "line_regex": r"^ok",
        "contains": ["required"],
        "contains_any": ["alpha", "beta"],
        "not_contains": ["bad"],
        "warn_if_missing": ["optional"],
        "non_empty": True,
    }
    assert _check(spec, stdout="bad\n", stderr="bad", returncode=1) == (
        [
            "returncode 1 != expected 0",
            "stdout line count 1 < min_lines 2",
            "no stdout line matches regex '^ok'",
            "stdout missing required substring 'required'",
            "stdout missing any of ['alpha', 'beta']",
            "stdout contains forbidden substring 'bad'",
            "stderr contains forbidden substring 'bad'",
        ],
        ["stdout missing optional substring 'optional'"],
    )
