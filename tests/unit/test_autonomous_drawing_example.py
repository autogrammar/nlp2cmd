"""Regression tests for autonomous drawing helper extraction."""
from __future__ import annotations

import asyncio
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/09_online_drawing/05_autonomous/run.py"


class _Assessment:
    def __init__(self, name):
        self.name = name


class _Report:
    def __init__(self, done=False):
        self.all_done = done
        self.progress_pct = 100 if done else 40
        self.remaining = [] if done else [_Assessment("star")]

    def summary(self):
        return "1/1" if self.all_done else "0/1"

    def next_actions(self):
        return [] if self.all_done else ["draw star"]


class _Canvas:
    width = 100
    height = 100
    url = "https://jspaint.example"
    vision_confirmed = False
    vision_description = ""


class _NavResult:
    success = True
    error = None
    canvas = _Canvas()


class _Scene:
    def summary(self):
        return "drawn scene"


class _Plan:
    def __init__(self, description=""):
        self.description = description
        self.objects = []

    def add(self, name, color):
        self.objects.append({"name": name, "color": color})

    @property
    def object_names(self):
        return [obj["name"] for obj in self.objects]


def _load(monkeypatch):
    drawing = types.ModuleType("nlp2cmd.skills.drawing")
    drawing.DrawingSkill = type("DrawingSkill", (), {
        "detect_shape": lambda self, text: "star",
        "detect_color": lambda self, text, default="": "#ff0000",
        "init_canvas": lambda self, w, h: None,
    })
    drawing.DrawNavigationSkill = type("DrawNavigationSkill", (), {
        "__init__": lambda self, **kw: None,
        "navigate": lambda self, *a, **kw: _async(_NavResult()),
    })
    drawing.DrawObjectSkill = type("DrawObjectSkill", (), {
        "__init__": lambda self, **kw: None,
        "draw_scene": lambda self, *a, **kw: _async(_Scene()),
        "draw": lambda self, *a, **kw: _async(None),
    })
    drawing.DrawValidationSkill = type("DrawValidationSkill", (), {
        "__init__": lambda self, **kw: None,
        "validate": lambda self, *a, **kw: _async(_Report()),
        "check_progress": lambda self, *a, **kw: _async(_Report(done=True)),
    })
    drawing.TaskPlan = _Plan
    drawing.ObjectFetcher = type("ObjectFetcher", (), {})
    drawing.ShapeRegistry = type("ShapeRegistry", (), {})
    renderers = types.ModuleType("nlp2cmd.skills.drawing.renderers")
    pw_renderer = types.ModuleType("nlp2cmd.skills.drawing.renderers.playwright")
    pw_renderer.PlaywrightRenderer = type("PlaywrightRenderer", (), {
        "__init__": lambda self, page: None,
        "screenshot": lambda self, path: _async(None),
    })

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
    name = "autonomous_drawing_contract"
    spec = importlib.util.spec_from_file_location(name, EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


async def _async(value):
    return value


def test_autonomous_pipeline_uses_helpers_and_finishes(monkeypatch):
    module = _load(monkeypatch)
    result = asyncio.run(module.run_autonomous(
        "red star", headless=True, max_iterations=2, verbose=False, use_vision=False,
    ))
    assert result["shapes"] == ["star"]
    assert result["progress"] == "1/1"
    assert result["all_done"] is True
    assert result["iterations"] == 1
    assert result["success"] is True
    assert set(result["screenshots"]) == {"initial", "final"}


def test_result_helpers_and_fix_loop_break_without_actions(monkeypatch):
    module = _load(monkeypatch)

    class _NoActionsReport(_Report):
        def next_actions(self):
            return []

        def summary(self):
            return "partial"

    report, iterations = asyncio.run(module._apply_fix_loop(
        object(), object(), None, _Plan("p"), _NoActionsReport(), _Canvas(), 3, False,
    ))
    assert iterations == 1 and report.summary() == "partial"
    assert module._result_icon(_Report(done=False)) == "⚠️"
    assert module._result_icon(_Report(done=True)) == "✅"
