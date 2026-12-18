"""PLF-142. A request to find a form must never authorize typing or submission."""

import json
from pathlib import Path

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter
from nlp2cmd.web_schema.form_data_loader import FormDataLoader


@pytest.fixture(params=["data", "src/nlp2cmd/data", "override"])
def keywords(request, monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[2]
    schema = root / request.param / "form_schema.json"
    if request.param == "override":
        schema = tmp_path / "form_schema.json"
        schema.write_text(
            json.dumps(
                {
                    "nlp_keywords": {
                        "fill_form_phrases": [
                            "znajdź formularz",
                            "znajdz formularz",
                            "znajdź formularz kontaktowy",
                            "znajdz formularz kontaktowy",
                            "find form",
                            "wypełnij formularz",
                            "fill form",
                            "znajdź formularz i wypełnij",
                        ]
                    }
                }
            )
        )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("nlp2cmd.web_schema.form_data_loader.find_data_file", lambda **kw: schema)
    loader = FormDataLoader()
    monkeypatch.setattr(BrowserAdapter, "_form_data_loader", loader)
    return loader


def _actions(text):
    adapter = BrowserAdapter()
    plan = json.loads(adapter.generate({"text": text}))
    return adapter.last_action_ir.action_id, [item["action"] for item in plan["actions"]]


@pytest.mark.parametrize("path", ["", "/contact"])
@pytest.mark.parametrize(
    "query",
    [
        "znajdź formularz",
        "znajdz formularz",
        "znajdź formularz kontaktowy",
        "ZNAJDZ FORMULARZ KONTAKTOWY",
        "find form",
    ],
)
def test_search_only_explores(keywords, path, query):
    assert _actions(f"wejdź na example.com{path}, {query}") == (
        "dom.explore_for_form",
        ["goto", "explore_for_form"],
    )


@pytest.mark.parametrize("command", ["wypełnij formularz", "fill form"])
def test_explicit_fill_on_known_page(keywords, command):
    assert _actions(f"wejdź na example.com/contact, {command}") == (
        "dom.goto_and_fill_form",
        ["goto", "fill_form"],
    )


def test_explicit_search_and_fill(keywords):
    assert _actions("wejdź na example.com/contact, znajdź formularz i wypełnij") == (
        "dom.explore_and_fill_form",
        ["goto", "explore_for_form", "fill_form"],
    )
