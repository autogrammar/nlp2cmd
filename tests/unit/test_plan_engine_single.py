"""Every action plan runs with the modular engine (PLF-133)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import nlp2cmd.pipeline_runner_plans as plans_module
from nlp2cmd.automation.action_planner import ActionPlan, ActionStep
from nlp2cmd.pipeline_runner_plans import PlanExecutionMixin

METHODS = pytest.mark.parametrize("method", ["execute_action_plan", "execute_action_plan_dispatch"])


class Runner(PlanExecutionMixin):
    headless = True
    video_fmt = None
    video_dir = "runner-dir"

    def __init__(self):
        self.steps = []

    def _execute_desktop_plan_step(self, step, variables):
        self.steps.append((step.action, dict(variables)))
        return "value"


@METHODS
def test_both_names_use_the_modular_engine(monkeypatch, method):
    calls = {}

    class FakeExecutor:
        def __init__(self, **options):
            calls["options"] = options

        def execute(self, **arguments):
            calls["arguments"] = arguments
            return "result"

    monkeypatch.setattr(plans_module, "PlanExecutor", FakeExecutor)
    runner = Runner()
    plan = SimpleNamespace(steps=[])
    assert getattr(runner, method)(plan, video_fmt="webm", confirm=True) == "result"
    assert calls["options"] == {
        "headless": True,
        "execute_step_fn": runner._execute_plan_step,
        "resolve_variables_fn": runner._resolve_plan_variables,
        "desktop_step_fn": runner._execute_desktop_plan_step,
    }
    assert calls["arguments"] == {
        "plan": plan,
        "dry_run": False,
        "video_fmt": "webm",
        "video_dir": "runner-dir",
        "confirm": True,
    }


@METHODS
def test_dry_run_lists_the_steps_only(method):
    runner = Runner()
    plan = ActionPlan(query="test", steps=[ActionStep("desktop_wait", params={"ms": 1})])
    result = getattr(runner, method)(plan, dry_run=True)
    assert result.success
    assert result.data == {"dry_run": True, "steps": [{"action": "desktop_wait", "params": {"ms": 1}}]}
    assert runner.steps == []


@METHODS
def test_desktop_plan_runs_and_stores_results(monkeypatch, method):
    monkeypatch.setenv("NLP2CMD_SAVE_EXECUTION_RECORD", "0")
    runner = Runner()
    steps = [ActionStep("desktop_wait", store_as="first"), ActionStep("desktop_click")]
    result = getattr(runner, method)(ActionPlan(query="test", steps=steps))
    assert result.success
    assert runner.steps == [("desktop_wait", {}), ("desktop_click", {"first": "value"})]
    assert result.data["mode"] == "desktop"
    assert [step["status"] for step in result.data["steps"]] == ["ok", "ok"]
