"""Regression tests for names that were used without being defined (PLF-122)."""

import asyncio
import importlib
import json
import re
import shutil
import socket
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse

import pytest


@pytest.mark.parametrize(
    ("module_name", "attribute", "expected"),
    [
        ("nlp2cmd.cli.commands.doctor", "shutil", shutil),
        ("nlp2cmd.cli.commands.doctor", "socket", socket),
        ("nlp2cmd.cli.commands.doctor", "subprocess", subprocess),
        ("nlp2cmd.cli.commands.doctor", "time", time),
        ("nlp2cmd.intelligent.dynamic_generator", "re", re),
        ("nlp2cmd.plan_execution.step_orchestrator", "Path", Path),
        ("nlp2cmd.schema_extraction.registry", "json", json),
        ("nlp2cmd.adapters.browser", "urlparse", urlparse),
    ],
)
def test_module_imports_standard_name(module_name, attribute, expected):
    assert getattr(importlib.import_module(module_name), attribute) is expected


def test_display_imports_rich_panel():
    from rich.panel import Panel

    assert importlib.import_module("nlp2cmd.cli.display").Panel is Panel


def test_registry_imports_command_schema():
    from nlp2cmd.schema_extraction.extractors import CommandSchema

    assert importlib.import_module("nlp2cmd.schema_extraction.registry").CommandSchema is CommandSchema


@pytest.mark.parametrize(
    ("module_name", "constants_module", "names"),
    [
        (
            "nlp2cmd.skills.drawing.draw_navigation_skill",
            "nlp2cmd.skills.drawing.navigation_constants",
            ["CANVAS_VERIFY_PROMPT", "FIND_POPUP_CLOSE_PROMPT", "FIND_TOOL_PROMPT",
             "POPUP_CSS_SELECTORS", "POPUP_TEXTS"],
        ),
        (
            "nlp2cmd.skills.drawing.draw_validation_skill",
            "nlp2cmd.skills.drawing.validation_constants",
            ["PROGRESS_CHECK_PROMPT", "TASK_VALIDATION_PROMPT"],
        ),
    ],
)
def test_drawing_skills_import_their_constants(module_name, constants_module, names):
    module = importlib.import_module(module_name)
    constants = importlib.import_module(constants_module)
    for name in names:
        assert getattr(module, name) is getattr(constants, name)


def test_site_explorer_imports_debug_flag():
    from nlp2cmd.web_schema import site_explorer, site_explorer_types

    assert site_explorer._DEBUG is site_explorer_types._DEBUG


def test_find_form_uses_the_requested_intent(monkeypatch):
    from nlp2cmd.web_schema.site_explorer import SiteExplorer

    explorer = SiteExplorer(max_depth=1, max_pages=4, headless=True)
    seen = []

    def fake_explore(self, page, url, depth, intent, explored_pages, base_domain):
        seen.append((url, intent))
        return SimpleNamespace(url=url, contact_field_count=2)

    monkeypatch.setattr(SiteExplorer, "_explore_recursive", fake_explore)

    result = explorer.find_form("https://example.com", intent="contact", page=object())

    assert result.success is True
    assert result.form_url.startswith("https://example.com/")
    assert seen and all(intent == "contact" for _, intent in seen)


class _Router:
    async def completion(self, prompt, task, max_tokens, temperature):
        plan = {
            "goal": "Open the docs page",
            "domain": "web",
            "steps": [{"action": "navigate", "description": "open docs", "url": "https://example.com/docs"}],
        }
        return SimpleNamespace(success=True, content=json.dumps(plan))


def test_orchestrator_plan_uses_the_llm_answer():
    from nlp2cmd.orchestration.orchestrator import Orchestrator

    schema = asyncio.run(Orchestrator(router=_Router(), enable_metrics=False).plan("open the docs"))

    assert schema.goal == "Open the docs page"
    assert [step.action for step in schema.steps] == ["navigate"]
