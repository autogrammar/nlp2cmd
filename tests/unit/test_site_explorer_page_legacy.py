"""Characterization tests for SiteExplorerPageMixin._analyze_page helpers."""
from __future__ import annotations

from nlp2cmd.web_schema.site_explorer_page import SiteExplorerPageMixin


class _Node:
    def __init__(self, tag, **attrs):
        self.tag = tag
        self.attrs = attrs

    def evaluate(self, script):
        return self.tag

    def get_attribute(self, name):
        return self.attrs.get(name)


class _Link(_Node):
    pass


class _Frame:
    def __init__(self, inputs=None, textareas=None):
        self.inputs = inputs or []
        self.textareas = textareas or []

    def query_selector_all(self, selector):
        if selector == 'input:not([type="hidden"])':
            return self.inputs
        if selector == 'textarea':
            return self.textareas
        return []


class _Iframe:
    def __init__(self, frame):
        self.frame = frame

    def content_frame(self):
        return self.frame


class _Page:
    def __init__(self, *, inputs=(), textareas=(), selects=(), iframes=(), nav=(), footer=(), all_links=()):
        self._inputs = list(inputs)
        self._textareas = list(textareas)
        self._selects = list(selects)
        self._iframes = list(iframes)
        self._nav = list(nav)
        self._footer = list(footer)
        self._all_links = list(all_links)

    def title(self):
        return "Example"

    def query_selector_all(self, selector):
        if selector == 'input:not([type="hidden"])':
            return self._inputs
        if selector == 'textarea':
            return self._textareas
        if selector == 'select':
            return self._selects
        if selector == 'iframe':
            return self._iframes
        if selector == self.first_selector:
            return self._nav
        if selector == 'footer a[href]':
            return self._footer
        if selector == 'a[href]':
            return self._all_links
        return []

    first_selector = 'nav a[href], header a[href], [role="navigation"] a[href]'


class _Explorer(SiteExplorerPageMixin):
    def __init__(self):
        self.scored = []

    def _score_page(self, page, url, info, intent="contact"):
        self.scored.append((info.form_count, info.contact_field_count, info.junk_field_count))
        return 0.5


def test_title_forms_and_field_categories():
    inputs = [
        _Node("input", type="email", name="email"),
        _Node("input", type="search", name="s"),
        _Node("input", type="text", name="message", placeholder="Your message"),
        _Node("input", type="text", name="author"),
        _Node("input", type="text", id="cky-consent"),
    ]
    textareas = [_Node("textarea", name="body")]
    selects = [_Node("select", name="country")]
    page = _Page(inputs=inputs, textareas=textareas, selects=selects)
    explorer = _Explorer()
    info = explorer._analyze_page(page, "https://example.com/")
    assert info.title == "Example"
    assert info.form_count == 7 and info.has_form is True
    assert info.junk_field_count == 4
    assert info.contact_field_count == 2
    assert info.score == 0.5
    assert explorer.scored[-1] == (7, 2, 4)


def test_iframe_forms_are_counted_when_main_page_has_no_form():
    first = _Iframe(None)
    second = _Iframe(_Frame([_Node("input"), _Node("input")], [_Node("textarea")]))
    third = _Iframe(_Frame([_Node("input")]))
    page = _Page(iframes=[first, second, third])
    explorer = _Explorer()
    info = explorer._analyze_page(page, "https://example.com/")
    assert info.has_form is True
    assert info.form_count == 3


def test_iframe_fallback_does_not_run_when_main_form_exists():
    page = _Page(inputs=[_Node("input", type="email")], iframes=[_Iframe(_Frame([_Node("input")]))])
    info = _Explorer()._analyze_page(page, "https://example.com/")
    assert info.form_count == 1 and info.contact_field_count == 1


def test_links_are_same_domain_filtered_and_deduplicated():
    fragment_twin = 'nav a[href], header a[href], [role="navigation"] a[href]'
    footer_twin = 'footer a[href]'
    first = _Link("a", href="/a#frag")
    second = _Link("a", href="/a/")
    external = _Link("a", href="https://other.example/x")
    pdf = _Link("a", href="/file.pdf")
    other = _Link("a", href="/b")
    page = _Page(nav=[first], footer=[second, external, pdf], all_links=[other])
    info = _Explorer()._analyze_page(page, "https://example.com/")
    assert info.links == ["https://example.com/a", "https://example.com/b"]
