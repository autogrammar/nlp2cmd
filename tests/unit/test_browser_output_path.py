"""Output paths with a directory in browser prompts (PLF-149)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter
from nlp2cmd.dom_actions.save import SaveToCsvAction, SaveToFileAction
from nlp2cmd.pipeline_runner_browser_multi_persist import BrowserMultiPersistMixin
from nlp2cmd.utils.output_path import prepare_output_path

DATA = [{"url": "https://firma.pl/a"}]


@pytest.mark.parametrize(
    ("text", "url", "filename"),
    [
        ("pobierz firmy z katalog.pl i zapisz do pliku wyniki/firmy.txt", "https://katalog.pl", "wyniki/firmy.txt"),
        ("pobierz firmy z katalog.pl i zapisz do pliku ~/firmy.csv", "https://katalog.pl", "~/firmy.csv"),
        ("zapisz do pliku /tmp/firmy.txt artykuł z example.com", "https://example.com", "/tmp/firmy.txt"),
        ("zapisz do pliku wyniki/firmy.txt artykuł z example.com/blog", "https://example.com/blog", "wyniki/firmy.txt"),
        ("go to x.com and save as ../out/data.csv", "https://x.com", "../out/data.csv"),
        ("go to x.com and save the results to ./data.csv", "https://x.com", "./data.csv"),
        ('go to x.com, save as "~/My files/out 1.csv"', "https://x.com", "~/My files/out 1.csv"),
        ("zapisz artykuł z example.com jako ~/a.txt", "https://example.com", "~/a.txt"),
        ("zapisz artykuł z example.com jako a.txt", "https://example.com", "a.txt"),
    ],
)
def test_output_path_and_address(text, url, filename):
    adapter = BrowserAdapter()
    adapter.generate({"text": text})
    params = adapter.last_action_ir.params
    assert (params["url"], params["save_filename"]) == (url, filename)


@pytest.mark.parametrize(
    "text",
    [
        "open example.org/docs/page.html",
        "save and go to example.org/docs/page.html",
        'save the page "https://example.org/docs/page.html"',
    ],
)
def test_addresses_are_not_output_paths(text):
    assert BrowserAdapter._extract_save_filename(text) is None
    assert BrowserAdapter._extract_url(text).rstrip('"') == "https://example.org/docs/page.html"


def test_home_is_expanded_and_directories_are_created(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    path = prepare_output_path("~/a/b/firmy.txt")
    assert path == tmp_path / "a/b/firmy.txt"
    assert path.parent.is_dir()


@pytest.mark.parametrize("action_cls", [SaveToFileAction, SaveToCsvAction])
def test_dom_actions_write_into_a_new_directory(tmp_path, action_cls):
    target = tmp_path / "new" / "out.csv"
    console = SimpleNamespace(print=lambda *a, **k: None)
    ctx = SimpleNamespace(action_spec={"filename": str(target)}, extracted_data=DATA, console=console)
    result = action_cls().execute(ctx)
    assert result.success, result.error
    assert "https://firma.pl/a" in target.read_text()


@pytest.mark.parametrize("method", ["_legacy_multi_save_to_file", "_legacy_multi_save_to_csv"])
def test_legacy_runner_writes_into_a_new_directory(tmp_path, method):
    target = tmp_path / "new" / "out.csv"
    console = SimpleNamespace(print=lambda *a, **k: None)
    state = SimpleNamespace(extracted_data=DATA, console_wrapper=console, console=console)
    getattr(BrowserMultiPersistMixin(), method)(state, {"filename": str(target)}, 0)
    assert "https://firma.pl/a" in target.read_text()
