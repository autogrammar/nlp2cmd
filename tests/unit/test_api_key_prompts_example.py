"""Regression tests for API key prompt expectation checks."""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/04_domain_specific/api_key_prompts.py"


def _load():
    name = "api_key_prompts_contract"
    spec = importlib.util.spec_from_file_location(name, EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class _Plan:
    def __init__(self, actions, source="service"):
        self.steps = [types.SimpleNamespace(action=a, description=f"step {a}") for a in actions]
        self.source = source
        self.confidence = 0.9


def _run(monkeypatch, example, actions, source="service"):
    module = _load()
    planner_mod = types.ModuleType("nlp2cmd.automation.action_planner")

    class ActionPlanner:
        def decompose_sync(self, query):
            return _Plan(actions, source)

    planner_mod.ActionPlanner = ActionPlanner
    monkeypatch.setitem(sys.modules, "nlp2cmd.automation.action_planner", planner_mod)
    return module.test_prompt(example, verbose=False)


def test_expected_actions_are_checked(monkeypatch):
    example = _load().PromptExample(
        query="q", provider="openrouter", expects_create=True, expects_save=True,
        expects_firefox=True, description="demo",
    )
    result = _run(monkeypatch, example, ["echo"])
    assert result["passed"] is False
    assert result["errors"] == [
        "Expected 'click' action for create-key flow",
        "Expected 'save_env' action",
        "Expected 'open_firefox_tab' action",
    ]


def test_expected_actions_pass_and_heuristic_is_rejected(monkeypatch):
    module = _load()
    example = module.PromptExample(
        query="q", provider="openrouter", expects_create=True, expects_save=True,
        expects_firefox=True, description="demo",
    )
    passed = _run(monkeypatch, example, ["click", "save_env", "open_firefox_tab"])
    assert passed["passed"] is True and passed["errors"] == []
    heuristic = _run(monkeypatch, module.PromptExample(query="q", provider="x", description="d"),
                     ["echo"], source="heuristic")
    assert heuristic["passed"] is False
    assert heuristic["errors"] == ["Plan fell to heuristic (service 'x' not resolved)"]


def test_prompt_example_defaults_and_check_table():
    module = _load()
    example = module.PromptExample(query="q", provider="p", description="d")
    assert (example.expects_create, example.expects_save, example.expects_firefox) == (False, False, False)
    assert module.EXPECTED_ACTION_CHECKS[0][0] == "expects_create"
    assert len(module.EXPECTED_ACTION_CHECKS) == 3
