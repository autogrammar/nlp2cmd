"""Regression tests for visual validator helper extraction."""
from __future__ import annotations

import asyncio
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/09_online_drawing/06_visual_validator/run.py"


class _Assessment:
    def __init__(self, name, value="wrong", issue="missing stroke"):
        self.name = name
        self.status = types.SimpleNamespace(value=value)
        self.issue = issue


class _Report:
    def __init__(self, done=False):
        self.all_done = done
        self.overall_match = 0.5
        self.validation_time_ms = 12.0
        self.scene_description = "a star"
        self.assessments = [_Assessment("star")]
        self.done = [] if not done else [_Assessment("star", "drawn", None)]
        self.remaining = [] if done else [_Assessment("star")]

    def summary(self):
        return "1/1" if self.all_done else "0/1"

    def next_actions(self):
        return [] if self.all_done else ["draw star"]


class _Plan:
    def __init__(self, description=""):
        self.description = description
        self.objects = []

    def add(self, name, color):
        self.objects.append({"name": name, "color": color})


class _Canvas:
    width = 100
    height = 100


class _NavResult:
    success = True
    error = None
    canvas = _Canvas()


def _async(value):
    async def coro():
        return value
    return coro()


def _load(monkeypatch):
    calls = {"draw": 0}

    drawing = types.ModuleType("nlp2cmd.skills.drawing")
    class DrawingSkill:
        def init_canvas(self, w, h):
            pass

    class DrawNavigationSkill:
        def __init__(self, **kw):
            pass
        async def navigate(self, *a, **kw):
            return _NavResult()

    class DrawObjectSkill:
        def __init__(self, **kw):
            pass
        async def draw(self, *a, **kw):
            calls["draw"] += 1
            return types.SimpleNamespace(
                status=types.SimpleNamespace(value="drawn"), source="vision"
            )

    class DrawValidationSkill:
        def __init__(self, **kw):
            pass
        async def validate(self, *a, **kw):
            return _Report()
        async def check_progress(self, *a, **kw):
            return _Report(done=True)
        @staticmethod
        def plan_from_description(desc):
            return _Plan(desc)

    drawing.DrawingSkill = DrawingSkill
    drawing.DrawNavigationSkill = DrawNavigationSkill
    drawing.DrawObjectSkill = DrawObjectSkill
    drawing.DrawValidationSkill = DrawValidationSkill
    drawing.TaskPlan = _Plan
    renderers = types.ModuleType("nlp2cmd.skills.drawing.renderers")
    pw_renderer = types.ModuleType("nlp2cmd.skills.drawing.renderers.playwright")
    class PlaywrightRenderer:
        def __init__(self, page):
            pass
        async def screenshot(self, path):
            Path(path).write_bytes(b"png")
    pw_renderer.PlaywrightRenderer = PlaywrightRenderer

    pw = types.ModuleType("playwright")
    async_api = types.ModuleType("playwright.async_api")
    class _Browser:
        async def new_page(self, **kw):
            return object()
        async def close(self):
            return None
    class _Chromium:
        async def launch(self, **kw):
            return _Browser()
    class _PW:
        chromium = _Chromium()
    class _Ctx:
        async def __aenter__(self):
            return _PW()
        async def __aexit__(self, *exc):
            return False
    async_api.async_playwright = lambda: _Ctx()
    pw.async_api = async_api
    for name, module in {
        "nlp2cmd": types.ModuleType("nlp2cmd"),
        "nlp2cmd.skills": types.ModuleType("nlp2cmd.skills"),
        "nlp2cmd.skills.drawing": drawing,
        "nlp2cmd.skills.drawing.renderers": renderers,
        "nlp2cmd.skills.drawing.renderers.playwright": pw_renderer,
        "playwright": pw,
        "playwright.async_api": async_api,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)
    name = "visual_validator_contract"
    spec = importlib.util.spec_from_file_location(name, EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module._HERE = ROOT / "examples/09_online_drawing/06_visual_validator"
    return module, calls


def test_draw_and_validate_reports_and_corrects(monkeypatch, tmp_path):
    module, calls = _load(monkeypatch)
    module._HERE = tmp_path
    (tmp_path / "screenshots").mkdir()
    (tmp_path / "logs").mkdir()
    result = asyncio.run(module.draw_and_validate(
        "star", "red", "red star", headless=True, correct=True, verbose=False, use_vision=False,
    ))
    assert result["shape"] == "star" and result["color"] == "red"
    assert result["progress"] == "1/1" and result["done"] == ["star"]
    assert result["remaining"] == [] and Path(result["screenshot"]).exists()
    assert calls["draw"] == 2
    saved = tmp_path / "logs/validation_star_red.json"
    assert saved.exists() and "red star" in saved.read_text()


def test_report_and_output_helpers_without_correction(monkeypatch):
    module, calls = _load(monkeypatch)
    output = module._build_output("star", "red", "red star", _Report(done=False), "shot.png", 9.5)
    assert output["progress"] == "0/1" and output["remaining"] == ["star"]
    assert output["time_ms"] == 9.5 and "done" in output
    module._print_validation_report("star", "red", "red star", _Report())
    assert module.ASSESSMENT_ICONS["drawn"] == "✅"
