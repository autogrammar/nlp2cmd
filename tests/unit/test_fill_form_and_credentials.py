"""Characterization tests for form filling and credential lookup (PLF-144)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from nlp2cmd.automation.credential import Credential
from nlp2cmd.automation.session_password_store import SessionPasswordStore
from nlp2cmd.web_schema.form_handler import FormData, FormHandler


class Element:
    """Records calls; the named calls fail."""

    def __init__(self, tag="input", type_=None, checked=False, failing=()):
        self.tag, self.type_, self.checked, self.failing = tag, type_, checked, failing
        self.calls: list[str] = []

    def _call(self, name):
        self.calls.append(name)
        if name in self.failing:
            raise RuntimeError(f"{name} failed")

    def evaluate(self, script):
        return self.tag

    def get_attribute(self, name):
        return self.type_ if name == "type" else None

    def is_checked(self):
        return self.checked

    def click(self, force=False):
        self._call("force-click" if force else "click")

    def fill(self, value):
        self._call(f"fill:{value}")

    def type(self, value, delay):
        self._call(f"type:{value}")

    def scroll_into_view_if_needed(self):
        self._call("scroll")

    def select_option(self, label):
        self._call(f"select:{label}")


def _fill(elements, values, *, submit_selector=None, submit=False, submit_fails=False):
    clicked = []

    def click(selector):
        clicked.append(selector)
        if submit_fails:
            raise RuntimeError("no button")

    page = SimpleNamespace(query_selector=elements.get, wait_for_timeout=lambda ms: None, click=click)
    lines = []
    handler = FormHandler(console=SimpleNamespace(print=lambda text, **options: lines.append(str(text))))
    handler._print_yaml = lambda payload: lines.append(payload)
    data = FormData(fields=values, submit_selector=submit_selector)
    return handler.fill_form(page, data, submit=submit), lines, clicked


@pytest.mark.parametrize("tag", ["input", "textarea", "div", "span"])
def test_text_is_filled_or_typed_when_filling_fails(tag):
    element = Element(tag)
    assert _fill({"#a": element}, {"#a": "x"})[0]
    assert element.calls == ["fill:x"]

    covered = Element(tag, failing=("fill:x", "scroll", "force-click", "fill:"))
    assert _fill({"#a": covered}, {"#a": "x"})[0]
    assert covered.calls == ["fill:x", "scroll", "force-click", "fill:", "type:x"]


def test_select_and_checkbox():
    select, empty, checked = Element("select"), Element(type_="checkbox"), Element(checked=True)
    result, lines, _ = _fill(
        {"#s": select, "#e": empty, "#c": checked}, {"#s": "PL", "#e": "on", "#c": "__checkbox__"}
    )
    assert result
    assert (select.calls, empty.calls, checked.calls) == (["select:PL"], ["click"], [])
    assert lines == [
        "[green]✓[/green] Filled: #s",
        "[green]✓[/green] Checked: #e",
        "[green]✓[/green] Checked: #c",
    ]


def test_missing_field_is_skipped_and_an_error_stops_the_form():
    after = Element()
    broken = Element("select", failing=("select:x",))
    result, lines, _ = _fill({"#b": broken, "#c": after}, {"#a": "x", "#b": "x", "#c": "x"})
    assert not result
    assert lines == [
        "[yellow]Field not found: #a[/yellow]",
        {"status": "form_fill_error", "selector": "#b", "error": "select:x failed"},
    ]
    assert after.calls == []


def test_submit_only_on_request():
    assert _fill({}, {}, submit_selector="#go")[2] == []
    assert _fill({}, {}, submit_selector="#go", submit=True)[::2] == (True, ["#go"])
    result, lines, _ = _fill({}, {}, submit_selector="#go", submit=True, submit_fails=True)
    assert not result
    assert lines == [{"status": "form_submit_error", "submit_selector": "#go", "error": "no button"}]


class Reader:
    def __init__(self, results=(), available=True, error=False):
        self.results, self.is_available, self.error = list(results), available, error
        self.searched: list[str] = []

    def available(self):
        return self.is_available

    def search(self, hostname):
        self.searched.append(hostname)
        if self.error:
            raise RuntimeError("locked")
        return self.results


def _credential(source):
    return Credential(url="https://example.com", hostname="example.com", username="user", password="placeholder", source=source)


def _store(*, env=None, keepassxc=None, bitwarden=None):
    store = SessionPasswordStore(backend="env")
    store._all_loaded = True
    store._env_reader = SimpleNamespace(get_credentials=lambda hostname: env)
    store._keepassxc_reader, store._bitwarden_reader = keepassxc, bitwarden
    return store


def test_environment_comes_first():
    reader = Reader([_credential("keepassxc")])
    assert _store(env=_credential("env"), keepassxc=reader).get_credentials("example.com").source == "env"
    assert reader.searched == []


@pytest.mark.parametrize("address", ["example.com", " Example.com ", "https://example.com/login"])
def test_password_manager_result_is_cached(address):
    reader = Reader([_credential("keepassxc")])
    store = _store(keepassxc=reader, bitwarden=Reader([_credential("bitwarden")]))
    assert store.get_credentials(address).source == "keepassxc"
    assert store.get_credentials(address).source == "keepassxc"
    assert reader.searched == ["example.com"]


@pytest.mark.parametrize(
    "keepassxc", [None, Reader(available=False), Reader(error=True), Reader([])], ids=["none", "off", "error", "empty"]
)
def test_bitwarden_is_used_when_keepassxc_has_no_result(keepassxc):
    store = _store(keepassxc=keepassxc, bitwarden=Reader([_credential("bitwarden")]))
    assert store.get_credentials("example.com").source == "bitwarden"


def test_no_credentials():
    assert _store(bitwarden=Reader([])).get_credentials("example.com") is None
