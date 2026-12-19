"""The extract_article step of browser plans (PLF-175)."""

from __future__ import annotations

from urllib.parse import urljoin

from nlp2cmd.pipeline_runner_browser_multi import BrowserMultiActionMixin
from nlp2cmd.pipeline_runner_browser_multi_persist import _entry_lines
from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.web_schema.form_data_loader import FormDataLoader

HOME = "http://site.test/"
BODY = "Pierwszy akapit artykułu. " * 8


class _Element:
    def __init__(self, text: str, href: str = "") -> None:
        self.text, self.href = text, href

    def get_attribute(self, _name: str) -> str:
        return self.href

    def inner_text(self) -> str:
        return self.text

    def count(self) -> int:
        return 1


class _Nothing:
    def count(self) -> int:
        return 0


class _Locator:
    def __init__(self, elements: list[_Element]) -> None:
        self.elements = elements

    def all(self) -> list[_Element]:
        return self.elements

    @property
    def first(self):
        return self.elements[0] if self.elements else _Nothing()


class _Page:
    def __init__(self, links: list[tuple[str, str]], body: str = BODY) -> None:
        self.url, self.links, self.body = HOME, links, body
        self.visited: list[str] = []

    def locator(self, selector: str) -> _Locator:
        if self.url == HOME and selector == "article a[href]":
            return _Locator([_Element(title, href) for title, href in self.links])
        if self.url != HOME and selector == "article" and self.body:
            return _Locator([_Element(self.body)])
        return _Locator([])

    def goto(self, url: str, **_kwargs) -> None:
        self.url = urljoin(self.url, url)
        self.visited.append(self.url)

    def wait_for_load_state(self, *_args, **_kwargs) -> None:
        pass

    def wait_for_timeout(self, _ms: int) -> None:
        pass


class _Console:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def print(self, text: str, **_kwargs) -> None:
        self.lines.append(text)


def _run(page: _Page, **spec):
    console = _Console()
    state = MultiActionState(
        page=page, context=None, url=HOME, schema_loader=FormDataLoader(),
        console=console, console_wrapper=console, confirm=True,
    )
    action = {"action": "extract_article", **spec}
    outcome = BrowserMultiActionMixin()._dispatch_legacy_multi_action(state, "extract_article", action, 1)
    return outcome, state, "\n".join(console.lines)


LINKS = [("Pogoda na jutro", "/pogoda"), ("Nowe procesory", "/procesory")]


def test_reads_the_first_article_about_the_topic():
    page = _Page(LINKS)
    outcome, state, shown = _run(page, topic="procesory")
    assert outcome is None
    assert page.visited == [HOME + "procesory"]
    assert BODY.strip() in shown
    assert _entry_lines(state.extracted_data)[0].startswith("Nowe procesory " + BODY[:20])


def test_lists_web_links_once_without_opening_them():
    links = [*LINKS, ("Pogoda na jutro", "/pogoda#komentarze"), ("Napisz", "mailto:a@b.test"),
             ("Menu", "javascript:void(0)"), ("Góra", "#top")]
    page = _Page(links)
    outcome, state, _ = _run(page, mode="list")
    assert outcome is None and page.visited == []
    assert _entry_lines(state.extracted_data) == [HOME + "pogoda", HOME + "procesory"]


def test_fails_instead_of_reading_an_article_about_something_else():
    page = _Page(LINKS)
    outcome, _, _ = _run(page, topic="piłka nożna")
    assert outcome.success is False and "piłka nożna" in outcome.error
    assert page.visited == []


def test_fails_without_links_or_text():
    assert _run(_Page([]))[0].error == "Action 1: No article links found"
    assert _run(_Page(LINKS, body="krótko"))[0].error == "Action 1: Could not extract article content"
