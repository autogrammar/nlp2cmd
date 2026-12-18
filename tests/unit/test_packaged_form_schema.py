"""PLF-151. Installed plans must not depend on the repository's data directory."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter
from nlp2cmd.utils.data_files import find_data_file

ROOT = Path(__file__).resolve().parents[2]
PACKAGED = ROOT / "src/nlp2cmd/data/form_schema.json"


def test_packaged_resource_matches_the_canonical_file():
    canonical = ROOT / "data/form_schema.json"
    assert PACKAGED.read_bytes() == canonical.read_bytes(), (
        "Update data/form_schema.json and run python tools/sync_form_schema.py --write"
    )


@pytest.fixture
def outside_project(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("NLP2CMD_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setattr(BrowserAdapter, "_form_data_loader", None)
    selected = find_data_file(explicit_path=None, default_filename="form_schema.json")
    resource = files("nlp2cmd").joinpath("data", "form_schema.json")
    assert selected is not None and selected.samefile(resource)
    assert selected.read_bytes() == PACKAGED.read_bytes()
    return BrowserAdapter()


@pytest.mark.parametrize(
    ("text", "actions"),
    [
        (
            'pobierz firmy z katalog.pl i zapisz jako "wyniki/firmy.json"',
            ["goto", "extract_companies", "save_to_file"],
        ),
        (
            "wyświetl artykuł z example.org i zapisz do pliku ~/wynik.json",
            ["goto", "extract_article", "save_to_file"],
        ),
        ("go to example.org and get companies", ["goto", "extract_companies"]),
        ("go to example.org and show article", ["goto", "extract_article"]),
        ("go to example.org and save results", ["goto", "save_to_file"]),
        ("wejdź na example.org/a, znajdź formularz", ["goto", "explore_for_form"]),
        ("go to example.org/contact, fill the form", ["goto", "fill_form"]),
    ],
)
def test_installed_actions(outside_project, text, actions):
    result = json.loads(outside_project.generate({"text": text}))
    assert [step["action"] for step in result.get("actions", [result])] == actions
    if "firmy.json" in text:
        assert result["url"] == "https://katalog.pl"
        assert result["actions"][-1]["filename"] == "wyniki/firmy.json"


def test_legacy_search_entries_do_not_allow_typing(outside_project):
    loader = outside_project.get_form_data_loader()
    fill = loader.get_nlp_keywords("fill_form_phrases")
    discovery = {
        "znajdź formularz",
        "znajdz formularz",
        "znajdź formularz kontaktowy",
        "znajdz formularz kontaktowy",
    }
    assert discovery.isdisjoint(fill)
    assert "wypełnij formularz" in fill
    assert "znajdź formularz i wypełnij" in fill
