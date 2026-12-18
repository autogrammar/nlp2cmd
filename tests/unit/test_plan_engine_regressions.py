"""Behaviour that the modular plan engine lost when it replaced the old one (PLF-156)."""

from __future__ import annotations

import sys
from types import SimpleNamespace

import pytest

import nlp2cmd.plan_execution.plan_executor as executor_module
from nlp2cmd.automation.action_planner import ActionPlan, ActionPlanner, ActionStep
from nlp2cmd.plan_execution import PlanExecutor, StepOrchestrator

OK = SimpleNamespace(passed=True, message="", suggestion="", details={})


class FakePage:
    def __init__(self, name):
        self.name = name
        self.url = ""
        self.video = None

    def is_closed(self):
        return True

    def title(self):
        return ""

    def bring_to_front(self):
        pass

    def wait_for_timeout(self, ms):
        pass


class FakeContext:
    def __init__(self):
        self.pages = [FakePage("tab 1")]

    def new_page(self):
        self.pages.append(FakePage(f"tab {len(self.pages) + 1}"))
        return self.pages[-1]

    def close(self):
        pass


@pytest.fixture
def run(monkeypatch, tmp_path):
    """Run a plan in a fake browser; returns the result and (action, tab) pairs."""
    playwright = pytest.importorskip("playwright.sync_api")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("NLP2CMD_SAVE_EXECUTION_RECORD", "0")
    monkeypatch.delenv("NLP2CMD_USE_FIREFOX_SESSIONS", raising=False)

    class FakePlaywright:
        def __enter__(self):
            launch = lambda **options: FakeContext()  # noqa: E731
            return SimpleNamespace(chromium=SimpleNamespace(launch_persistent_context=launch))

        def __exit__(self, *exc):
            return False

    monkeypatch.setattr(playwright, "sync_playwright", FakePlaywright)

    def execute(plan, orchestrator=None, fail=()):
        calls = []

        def step_fn(page, context, step, variables):
            calls.append((step.action, page.name))
            if step.action in fail:
                raise RuntimeError("step failed")

        executor = PlanExecutor(execute_step_fn=step_fn)
        executor._create_orchestrator = lambda plan: orchestrator or StepOrchestrator()
        return executor.execute(plan, video_dir=str(tmp_path)), calls

    return execute


def _plan(*steps):
    return ActionPlan(query="test", steps=list(steps))


def test_steps_after_new_tab_use_the_new_tab(run):
    plan = ActionPlanner()._try_multi_tab_decomposition("otwórz 3 taby google.com github.com example.com")
    result, calls = run(plan)
    assert result.success
    assert calls == [("navigate", "tab 1"), ("navigate", "tab 2"), ("navigate", "tab 3")]


class FakeFallback:
    def __init__(self, steps):
        self.steps = steps

    def generate_fallback(self, context, page):
        return SimpleNamespace(
            success=True, strategy="llm", message="", extracted_value=None, replacement_steps=self.steps
        )


def test_invalid_replacement_steps_are_dropped(run):
    steps = [
        {"action": "save_env", "params": {"var_name": "UNKNOWN", "value": "x"}},
        {"action": "", "params": {}},
        "not a step",
        {"action": "wait", "params": {"ms": 1}},
    ]
    orchestrator = StepOrchestrator(fallback_engine=FakeFallback(steps))
    result, calls = run(_plan(ActionStep("click")), orchestrator, fail=("click",))
    assert calls == [("click", "tab 1"), ("wait", "tab 1")]
    assert [step["status"] for step in result.data["steps"]] == ["fallback_injected", "ok"]


def test_a_step_is_retried_when_no_replacement_step_is_valid(run):
    orchestrator = StepOrchestrator(fallback_engine=FakeFallback([{"action": "verify_env", "params": {}}]))
    result, calls = run(_plan(ActionStep("click")), orchestrator, fail=("click",))
    assert calls == [("click", "tab 1"), ("click", "tab 1")]
    assert not result.success
    assert result.data["steps"][0]["status"] == "failed"


def test_failed_pre_check_is_reported_as_a_warning(run):
    failed = SimpleNamespace(passed=False, message="no session", suggestion="", details={})
    validator = SimpleNamespace(
        validate_pre=lambda *args: failed, validate_post=lambda *args: OK, summary=lambda: {}
    )
    result, _ = run(_plan(ActionStep("wait")), StepOrchestrator(validator=validator))
    assert result.success
    assert (result.data["steps"][0]["status"], result.data["steps"][0]["error"]) == ("warning_pre", "no session")


@pytest.mark.parametrize(
    ("value", "steps", "status"),
    [
        ("found", None, "ok_fallback"),
        (None, [{"action": "wait", "params": {"ms": 1}}], "fallback_injected"),
        (None, [{"action": "verify_env", "params": {}}], "failed_validation"),
    ],
)
def test_status_of_a_step_that_fails_its_post_check(run, value, steps, status):
    """A step with replacement steps did not succeed itself (PLF-157)."""
    failed = SimpleNamespace(passed=False, message="wrong page", suggestion="", details={})
    validator = SimpleNamespace(
        validate_pre=lambda *args: OK,
        validate_post=lambda action, *args: failed if action == "navigate" else OK,
        summary=lambda: {},
    )
    fallback = SimpleNamespace(
        generate_fallback=lambda context, page: SimpleNamespace(
            success=True, strategy="llm", message="", extracted_value=value, replacement_steps=steps
        )
    )
    orchestrator = StepOrchestrator(validator=validator, fallback_engine=fallback)
    result, _ = run(_plan(ActionStep("navigate")), orchestrator)
    assert result.data["steps"][0]["status"] == status


@pytest.mark.parametrize(
    ("answer", "expected"),
    [((True, "chosen"), (True, "chosen")), ((False, ""), (False, "./recordings"))],
)
def test_the_recording_question_is_asked_once(monkeypatch, answer, expected):
    questions = []

    def ask(console):
        questions.append(1)
        return answer

    recorder = SimpleNamespace(start_recording=lambda name_prefix: None)
    monkeypatch.setattr(executor_module, "ask_for_video_recording", ask)
    monkeypatch.setattr(executor_module, "VideoRecorder", lambda output_dir: recorder)
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(isatty=lambda: True))
    assert PlanExecutor()._setup_video_recording(None, None, True, None) == expected
    assert len(questions) == 1
