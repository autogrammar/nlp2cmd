"""Characterization tests for BrowserDispatchMixin._run_dom_multi_action_dispatch."""

from __future__ import annotations

import sys
import types

import pytest

from nlp2cmd import pipeline_runner_browser_dispatch as bd
from nlp2cmd.dom_actions import ActionResult


class _FakeConsole:
    printed: list[str] = []

    def print(self, message: str) -> None:
        _FakeConsole.printed.append(message)


class _FakeMarkdownConsoleWrapper:
    def __init__(self, console: _FakeConsole, *, enable_markdown: bool = False) -> None:
        self.console = console
        self.enable_markdown = enable_markdown


class _FakeContext:
    def __init__(self, options: dict[str, object]) -> None:
        self.options = options
        self.pages = 0

    def new_page(self) -> object:
        self.pages += 1
        return object()


class _FakeBrowser:
    def __init__(self) -> None:
        self.closed = 0
        self.launch_kwargs: dict[str, object] | None = None
        self.contexts: list[_FakeContext] = []
        self.context_error: Exception | None = None

    def new_context(self, **options: object) -> _FakeContext:
        if self.context_error is not None:
            raise self.context_error
        context = _FakeContext(options)
        self.contexts.append(context)
        return context

    def close(self) -> None:
        self.closed += 1


class _FakeChromium:
    def __init__(self, browser: _FakeBrowser) -> None:
        self.browser = browser

    def launch(self, **kwargs: object) -> _FakeBrowser:
        self.browser.launch_kwargs = kwargs
        return self.browser


class _FakePlaywright:
    def __init__(self, chromium: _FakeChromium) -> None:
        self.chromium = chromium


class _FakePlaywrightContext:
    def __init__(self, playwright: _FakePlaywright) -> None:
        self.playwright = playwright

    def __enter__(self) -> _FakePlaywright:
        return self.playwright

    def __exit__(self, *args: object) -> bool:
        return False


class _PlaywrightEnvironment:
    def __init__(self) -> None:
        self.browser = _FakeBrowser()
        self.chromium = _FakeChromium(self.browser)
        self.started = 0

    def sync_playwright(self) -> _FakePlaywrightContext:
        self.started += 1
        return _FakePlaywrightContext(_FakePlaywright(self.chromium))


class _FakeFormDataLoader:
    sites: list[str] = []
    options: dict[str, object] = {"locale": "pl-PL"}

    def __init__(self, site: str) -> None:
        _FakeFormDataLoader.sites.append(site)

    def get_browser_context_options(self) -> dict[str, object]:
        return dict(_FakeFormDataLoader.options)


class _FakeVideoRecorder:
    instances: list["_FakeVideoRecorder"] = []
    path: str | None = "/tmp/recordings/video.mp4"

    def __init__(self, *, output_dir: str) -> None:
        self.output_dir = output_dir
        self.started = 0
        _FakeVideoRecorder.instances.append(self)

    def start_recording(self, *, name_prefix: str) -> str | None:
        self.started += 1
        self.name_prefix = name_prefix
        return _FakeVideoRecorder.path


class _FakeDispatcher:
    handlers: set[str] = set()
    responses: dict[str, ActionResult] = {}
    calls: list[dict[str, object]] = []
    extracted_updates: list[dict[str, object]] = []
    error: Exception | None = None

    @classmethod
    def has_handler(cls, action: str) -> bool:
        return action in cls.handlers

    @classmethod
    def dispatch(cls, **kwargs: object) -> ActionResult:
        cls.calls.append(kwargs)
        if cls.error is not None:
            raise cls.error
        for item in cls.extracted_updates:
            kwargs["extracted_data"].append(item)
        response = cls.responses.get(str(kwargs["action"]))
        return response if response is not None else ActionResult(success=True)


@pytest.fixture(autouse=True)
def _isolate_dispatch_dependencies(
    monkeypatch: pytest.MonkeyPatch,
) -> _PlaywrightEnvironment:
    environment = _PlaywrightEnvironment()
    sync_module = types.ModuleType("playwright.sync_api")
    sync_module.sync_playwright = environment.sync_playwright
    parent_module = types.ModuleType("playwright")
    parent_module.__path__ = []
    parent_module.sync_api = sync_module
    monkeypatch.setitem(sys.modules, "playwright", parent_module)
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_module)

    _FakeConsole.printed = []
    _FakeFormDataLoader.sites = []
    _FakeFormDataLoader.options = {"locale": "pl-PL"}
    _FakeVideoRecorder.instances = []
    _FakeVideoRecorder.path = "/tmp/recordings/video.mp4"
    _FakeDispatcher.handlers = set()
    _FakeDispatcher.responses = {}
    _FakeDispatcher.calls = []
    _FakeDispatcher.extracted_updates = []
    _FakeDispatcher.error = None

    debug_messages: list[str] = []
    monkeypatch.setattr(bd, "Console", _FakeConsole)
    monkeypatch.setattr(bd, "_MarkdownConsoleWrapper", _FakeMarkdownConsoleWrapper)
    monkeypatch.setattr(bd, "VideoRecorder", _FakeVideoRecorder)
    monkeypatch.setattr(bd, "ActionDispatcher", _FakeDispatcher)
    monkeypatch.setattr(bd, "_debug", debug_messages.append)

    from nlp2cmd.web_schema import form_data_loader as form_data_loader_module

    monkeypatch.setattr(form_data_loader_module, "FormDataLoader", _FakeFormDataLoader)
    environment.debug_messages = debug_messages
    return environment


def _run(
    *,
    payload: dict[str, object],
    dry_run: bool = False,
    web_url: str | None = "https://example.test",
    video_fmt: str | None = None,
    video_dir: str | None = None,
) -> object:
    mixin = bd.BrowserDispatchMixin()
    mixin.headless = True
    return mixin._run_dom_multi_action_dispatch(
        payload,
        dry_run=dry_run,
        confirm=True,
        web_url=web_url,
        video_fmt=video_fmt,
        video_dir=video_dir,
    )


def test_missing_url_returns_failure_without_browser(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    result = _run(payload={"actions": []}, web_url=None)

    assert result.success is False
    assert result.kind == "dom"
    assert result.error == "Missing url for multi-action"
    assert _isolate_dispatch_dependencies.started == 0


def test_dry_run_lists_actions_without_browser(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    actions = [{"action": "goto"}, {"action": "fill_form"}]
    result = _run(payload={"actions": actions}, dry_run=True)

    assert result.success is True
    assert result.kind == "dom"
    assert result.data == {
        "dry_run": True,
        "url": "https://example.test",
        "actions": actions,
        "dispatcher": "v2",
    }
    assert _isolate_dispatch_dependencies.started == 0


def test_playwright_import_failure_returns_error(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "playwright.sync_api", None)

    result = _run(payload={"actions": []})

    assert result.success is False
    assert result.kind == "dom"
    assert result.error.startswith("Playwright not available:")
    assert _isolate_dispatch_dependencies.browser.closed == 0


def test_dispatches_actions_updates_url_and_stops_when_requested(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    actions = [{"action": "goto"}, {"action": "fill_form"}, {"action": "save"}]
    _FakeDispatcher.handlers = {"goto", "fill_form", "save"}
    _FakeDispatcher.responses = {
        "goto": ActionResult(success=True, data={"url": "https://next.test"}, should_continue=True),
        "fill_form": ActionResult(success=True, should_continue=False),
    }
    _FakeDispatcher.extracted_updates = [{"name": "field", "value": "value"}]
    result = _run(payload={"actions": actions})

    assert result.success is True
    assert result.kind == "dom"
    assert result.data == {
        "url": "https://next.test",
        "actions_executed": 3,
        "extracted_count": 2,
        "extracted_data": [
            {"name": "field", "value": "value"},
            {"name": "field", "value": "value"},
        ],
        "dispatcher": "v2",
    }
    assert [call["action"] for call in _FakeDispatcher.calls] == ["goto", "fill_form"]
    assert _FakeFormDataLoader.sites == ["https://example.test"]
    browser = _isolate_dispatch_dependencies.browser
    assert browser.launch_kwargs == {"headless": True}
    assert browser.closed == 1
    assert browser.contexts[0].options == {"locale": "pl-PL"}
    assert browser.contexts[0].pages == 1
    assert any(
        "action[0] (v2): executing 'goto'" in line
        for line in _isolate_dispatch_dependencies.debug_messages
    )
    assert any(
        "completed in" in line
        for line in _isolate_dispatch_dependencies.debug_messages
    )


def test_action_failure_returns_index_and_closes_browser(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    _FakeDispatcher.handlers = {"bad"}
    _FakeDispatcher.responses = {
        "bad": ActionResult(success=False, error="bad action", should_continue=True)
    }

    result = _run(payload={"actions": [{"action": "bad"}, {"action": "goto"}]})

    assert result.success is False
    assert result.error == "bad action"
    assert result.data == {"action_index": 0, "action": "bad"}
    assert _isolate_dispatch_dependencies.browser.closed == 1


def test_missing_handler_returns_legacy_fallback_error(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    result = _run(payload={"actions": [{"action": "unknown"}]})

    assert result.success is False
    assert result.error == (
        "Action 'unknown' not yet implemented in v2 dispatcher. "
        "Use legacy _run_dom_multi_action."
    )
    assert result.data == {"action_index": 0, "action": "unknown"}
    assert _FakeDispatcher.calls == []
    assert _isolate_dispatch_dependencies.browser.closed == 1


def test_exception_during_dispatch_returns_failure_and_closes_browser(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    _FakeDispatcher.handlers = {"goto"}
    _FakeDispatcher.error = RuntimeError("boom")

    result = _run(payload={"actions": [{"action": "goto"}]})

    assert result.success is False
    assert result.error == "Multi-action v2 execution failed: boom"
    assert _isolate_dispatch_dependencies.browser.closed == 1


def test_video_recording_prints_and_sets_context_options(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    result = _run(payload={"actions": []}, video_fmt="mp4")

    assert result.success is True
    assert _FakeConsole.printed == ["[dim]🎥 Recording: /tmp/recordings/video.mp4[/dim]"]
    context = _isolate_dispatch_dependencies.browser.contexts[0]
    assert context.options == {
        "locale": "pl-PL",
        "record_video_dir": "./recordings",
        "record_video_size": {"width": 1280, "height": 720},
    }
    assert _FakeVideoRecorder.instances[0].output_dir == "./recordings"
    assert _FakeVideoRecorder.instances[0].name_prefix == "browser_automation_v2"


def test_video_recording_without_path_leaves_context_options(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    _FakeVideoRecorder.path = None

    result = _run(payload={"actions": []}, video_fmt="mp4", video_dir="custom-dir")

    assert result.success is True
    assert _FakeConsole.printed == []
    assert _FakeVideoRecorder.instances[0].output_dir == "custom-dir"
    assert _isolate_dispatch_dependencies.browser.contexts[0].options == {
        "locale": "pl-PL"
    }


def test_browser_context_setup_failure_propagates(
    _isolate_dispatch_dependencies: _PlaywrightEnvironment,
) -> None:
    _isolate_dispatch_dependencies.browser.context_error = RuntimeError(
        "context failed"
    )

    with pytest.raises(RuntimeError, match="context failed"):
        _run(payload={"actions": []})