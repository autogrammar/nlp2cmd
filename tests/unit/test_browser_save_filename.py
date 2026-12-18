"""Output file names that are quoted or follow "save as" (PLF-140)."""

from __future__ import annotations

import json

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter


def _actions(text):
    payload = json.loads(BrowserAdapter().generate({"text": text}))
    return payload.get("actions", [])


def _save_action(text):
    return next((a for a in _actions(text) if a["action"].startswith("save_to_")), None)


@pytest.mark.parametrize(
    ("text", "action", "filename"),
    [
        ('pobierz firmy z katalog.pl i zapisz jako "firmy.json"', "save_to_file", "firmy.json"),
        ("pobierz firmy z katalog.pl i zapisz jako firmy.json", "save_to_file", "firmy.json"),
        ("pobierz firmy z katalog.pl i zapisz 'firmy.txt'", "save_to_file", "firmy.txt"),
        ('go to x.com and save as "out.csv"', "save_to_csv", "out.csv"),
        ("go to x.com and save the results as my-out.v2.csv", "save_to_csv", "my-out.v2.csv"),
        ("go to x.com and save as out.csv.", "save_to_csv", "out.csv"),
    ],
)
def test_named_file_adds_the_save_action(text, action, filename):
    assert _save_action(text) == {"action": action, "filename": filename}


@pytest.mark.parametrize(
    "text",
    [
        'wejdź na x.com, wpisz w pole: "example.com"',
        'go to x.com and type "report.pdf" and press enter',
        'otwórz "example.org"',
        "go to x.com and save the table from 'example.com'",
        "go to x.com, save, type 'report.pdf'",
    ],
)
def test_other_dotted_names_are_not_output_files(text):
    assert _save_action(text) is None


def test_existing_file_phrase_still_wins():
    assert _save_action('zapisz z x.com do pliku "firmy.txt"')["filename"] == "firmy.txt"
