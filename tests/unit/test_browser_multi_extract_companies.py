"""Characterization tests for the legacy multi-company extraction (PLF-132)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import nlp2cmd.pipeline_runner_browser_multi_extract as extract_module
from nlp2cmd.pipeline_runner_browser_multi_extract import BrowserMultiExtractMixin
from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState

LISTING = "https://www.oferteo.pl/firmy/gdansk"


class FakePage:
    """Scripted page; its clock moves only when the code waits."""

    def __init__(self, url, *, links=(), websites=None, any_links=None, missing=()):
        self.url = url
        self.links = list(links)
        self.websites = websites or {}
        self.any_links = any_links
        self.missing = set(missing)
        self.visited: list[str] = []
        self.clock = 0.0

    def wait_for_load_state(self, state, timeout):
        pass

    def wait_for_timeout(self, ms):
        self.clock += ms / 1000

    def title(self):
        return "Title"

    def goto(self, url, wait_until, timeout):
        self.visited.append(url)
        self.url = url
        return SimpleNamespace(status=404 if url in self.missing else 200)

    def go_back(self, wait_until, timeout):
        raise RuntimeError("no history")

    def evaluate(self, script):
        if "scroll" in script:
            return None
        if "looksLikeCompany" in script:
            return self.links
        if "maybe_bot" in script:
            return {"links_total": 0}
        if "externalPatterns" in script:
            return self.websites.get(self.url)
        if "links.slice(0, 50)" in script:
            return self.any_links
        return len(self.links)


def link(number):
    return {"name": f"Firma {number}", "href": f"/firma/{number}"}


def profile(number):
    return f"https://www.oferteo.pl/firma/{number}"


@pytest.fixture
def extract(monkeypatch):
    def run(page, **action):
        lines: list[str] = []
        runner = BrowserMultiExtractMixin()
        runner._dismiss_popups = lambda page, loader: None
        monkeypatch.setattr(extract_module, "time", SimpleNamespace(time=lambda: page.clock))
        state = MultiActionState(
            page=page,
            context=None,
            url=page.url,
            schema_loader=None,
            console=None,
            console_wrapper=SimpleNamespace(print=lambda text, language: lines.append(text)),
            confirm=False,
        )
        result = runner._legacy_multi_extract_companies(state, action, 3)
        return result, state.extracted_data, lines

    return run


def test_collects_websites_and_keeps_companies_without_one(extract):
    page = FakePage(LISTING, links=[link(1), link(2), link(1)], websites={profile(1): "firma1.pl"})
    result, rows, lines = extract(page)
    assert result is None
    assert rows == [
        {"name": "Firma 1", "oferteo_url": profile(1), "website": "https://firma1.pl"},
        {"name": "Firma 2", "oferteo_url": profile(2), "website": ""},
    ]
    assert "\n✅ Extracted 2 companies with websites:" in lines


def test_stops_after_the_requested_number_of_websites(extract):
    page = FakePage(
        LISTING,
        links=[link(n) for n in range(5)],
        websites={profile(n): f"https://f{n}.pl" for n in range(5)},
    )
    _, rows, _ = extract(page, max_companies=2)
    assert [row["website"] for row in rows] == ["https://f0.pl", "https://f1.pl"]


def test_saves_profile_addresses_when_no_website_is_public(extract):
    page = FakePage(LISTING, links=[link(n) for n in range(40)])
    _, rows, _ = extract(page, max_companies=30)
    assert [row["oferteo_url"] for row in rows] == [profile(n) for n in range(30)]
    assert len([url for url in page.visited if "/firma/" in url]) == 25


def test_stops_visiting_profiles_after_the_time_budget(extract):
    page = FakePage(LISTING, links=[link(n) for n in range(20)], websites={profile(0): "https://f0.pl"})
    page.go_back = lambda wait_until, timeout: page.wait_for_timeout(50_000)
    _, rows, _ = extract(page)
    assert [row["name"] for row in rows] == ["Firma 0", "Firma 1"]


def test_homepage_opens_the_first_working_city_listing(extract):
    page = FakePage("https://www.oferteo.pl/", links=[link(1)], missing=[LISTING])
    _, _, lines = extract(page)
    assert page.visited[:2] == [LISTING, "https://www.oferteo.pl/firmy/gda%C5%84sk"]
    assert lines[0].startswith("status: oferteo_nav_attempts")
    assert "status: 404" in lines[0]


def test_global_catalog_opens_the_city_listing(extract):
    page = FakePage("https://www.oferteo.pl/katalog-firm", links=[link(1)])
    extract(page)
    assert page.visited[0] == LISTING


def test_oferteo_without_profiles_fails_with_details(extract):
    result, rows, _ = extract(FakePage(LISTING))
    assert (result.success, result.error) == (False, "No company profile links found on Oferteo")
    assert result.data == {"url": LISTING, "title": "Title", "attempts": [], "sample": {"links_total": 0}}
    assert rows == []


def test_other_portals_fall_back_to_any_link(extract):
    page = FakePage(
        "https://panorama.pl/firmy",
        any_links=[{"name": "Abc", "href": "abc"}, "not a link"],
        websites={"https://panorama.pl/abc": "https://abc.pl"},
    )
    _, rows, _ = extract(page)
    assert rows == [{"name": "Abc", "oferteo_url": "https://panorama.pl/abc", "website": "https://abc.pl"}]


def test_reports_no_links_and_page_errors(extract):
    result, _, _ = extract(FakePage("https://panorama.pl/firmy", any_links=[]))
    assert result.error == "No company links found"
    page = FakePage(LISTING)
    page.wait_for_load_state = lambda state, timeout: (_ for _ in ()).throw(RuntimeError("closed"))
    result, _, _ = extract(page)
    assert result.error == "Action 3: Deep company extraction failed: closed"


@pytest.mark.parametrize(
    ("found", "website"),
    [
        ("https://abc.pl/kontakt", "https://abc.pl/kontakt"),
        ("abc.pl", "https://abc.pl"),
        ("https://www.oferteo.pl/redirect?url=https%3A%2F%2Fabc.pl", "https://abc.pl"),
        ("https://www.oferteo.pl/redirect?id=1", ""),
        ("https://facebook.com/abc", ""),
        ("https://bit.ly/abc", ""),
        (None, ""),
        (5, ""),
    ],
)
def test_website_filter(extract, found, website):
    page = FakePage(LISTING, links=[link(1)], websites={profile(1): found})
    _, rows, _ = extract(page)
    assert rows == [{"name": "Firma 1", "oferteo_url": profile(1), "website": website}]
