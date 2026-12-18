"""The company website filter compares host names, not substrings (PLF-155)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from nlp2cmd.dom_actions.companies import ExtractCompaniesAction
from nlp2cmd.dom_actions.save import SaveToFileAction
from nlp2cmd.pipeline_runner_browser_multi_extract import BrowserMultiExtractMixin
from nlp2cmd.pipeline_runner_browser_multi_persist import BrowserMultiPersistMixin
from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState

COMPANY_SITES = [
    "https://budmex.com",
    "https://www.fedex.com/pl",
    "https://notfacebook.com",
    "https://firma.pl/?from=facebook.com",
]
PLATFORM_SITES = [
    "https://x.com/firma",
    "https://www.facebook.com/firma",
    "https://pl-pl.Facebook.com/firma",
    "https://play.google.com/store",
    "https://www.oferteo.pl/firma/1",
]

ALL_SITES = [(url, True) for url in COMPANY_SITES] + [(url, False) for url in PLATFORM_SITES]


@pytest.mark.parametrize(("url", "accepted"), ALL_SITES)
def test_dom_action_extraction(url, accepted):
    page = SimpleNamespace(evaluate=lambda script: url)
    assert ExtractCompaniesAction()._find_external_website(page) == (url if accepted else None)


@pytest.mark.parametrize(("url", "accepted"), ALL_SITES)
def test_legacy_extraction(url, accepted):
    page = SimpleNamespace(
        goto=lambda *a, **k: None, wait_for_timeout=lambda ms: None, evaluate=lambda script: url
    )
    console = SimpleNamespace(print=lambda *a, **k: None)
    state = MultiActionState(
        page=page, context=None, url="", schema_loader=None, console=None, console_wrapper=console, confirm=False
    )
    runner = BrowserMultiExtractMixin()
    runner._dismiss_popups = lambda page, loader: None
    link = {"name": "Firma", "href": "https://www.oferteo.pl/firma/1"}
    row = runner._read_company_profile(state, link, "https://www.oferteo.pl/", "1/1")
    assert row["website"] == (url if accepted else "")


def _save_with_dom_action(records, target):
    console = SimpleNamespace(print=lambda *a, **k: None)
    ctx = SimpleNamespace(action_spec={"filename": str(target)}, extracted_data=records, console=console)
    assert SaveToFileAction().execute(ctx).success


def _save_with_legacy_runner(records, target):
    console = SimpleNamespace(print=lambda *a, **k: None)
    state = SimpleNamespace(extracted_data=records, console_wrapper=console, console=console)
    BrowserMultiPersistMixin()._legacy_multi_save_to_file(state, {"filename": str(target)}, 0)


@pytest.mark.parametrize("save", [_save_with_dom_action, _save_with_legacy_runner])
def test_saving_keeps_company_sites_only(tmp_path, save):
    records = [
        {"name": url, "oferteo_url": "https://www.oferteo.pl/firma/1", "website": url}
        for url in COMPANY_SITES + PLATFORM_SITES
    ]
    target = tmp_path / "firmy.txt"
    save(records, target)
    assert target.read_text(encoding="utf-8").splitlines() == COMPANY_SITES
