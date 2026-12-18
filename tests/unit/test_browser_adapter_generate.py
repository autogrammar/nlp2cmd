"""Characterization tests for BrowserAdapter.generate (PLF-129).

Each case pins the action list, plan id, params and explanation.
"""

from __future__ import annotations

import json

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter

URL = "https://example.com"
DEEP = "https://example.com/kontakt"


def _generate(text, **plan):
    adapter = BrowserAdapter()
    dsl = adapter.generate({"text": text, **plan})
    return adapter.last_action_ir, json.loads(dsl)


def test_goto_only_uses_the_single_action_payload():
    ir, payload = _generate(f"wejdź na {URL}")
    assert payload == {"dsl": "dom_dql.v1", "action": "goto", "url": URL, "params": {}}
    assert (ir.action_id, ir.explanation, ir.confidence) == ("dom.goto", "browser adapter: goto", 0.8)
    assert ir.params == {"url": URL}


def test_no_url_gives_no_plan():
    adapter = BrowserAdapter()
    assert adapter.generate({"text": "otwórz przeglądarkę"}) == "# Could not generate command"
    assert adapter.last_action_ir is None


@pytest.mark.parametrize(
    ("plan", "url"),
    [
        ({"entities": {"url": " https://a.b/c "}}, "https://a.b/c"),
        ({"entities": {"target": "https://t.io"}}, "https://t.io"),
        ({"entities": {"url": 5}}, "https://x.com"),
        ({"entities": "bad"}, "https://x.com"),
    ],
)
def test_entity_url_wins_over_text_when_usable(plan, url):
    _, payload = _generate("open x.com", **plan)
    assert payload["url"] == url


def test_query_key_and_confidence():
    adapter = BrowserAdapter()
    adapter.generate({"query": "open x.com", "confidence": 0.3})
    assert adapter.last_action_ir.params == {"url": "https://x.com"}
    assert adapter.last_action_ir.confidence == 0.3


@pytest.mark.parametrize(
    ("text", "action_id", "actions", "explanation"),
    [
        (
            f"wejdź na {URL}, wypełnij formularz",
            "dom.explore_and_fill_form",
            [{"action": "explore_for_form", "intent": "contact"}, {"action": "fill_form"}],
            f"browser adapter: explore {URL} for contact form and fill",
        ),
        (
            f"wejdź na {DEEP}, wypełnij formularz",
            "dom.goto_and_fill_form",
            [{"action": "fill_form"}],
            f"browser adapter: goto {DEEP} and fill form",
        ),
        (
            f"wejdź na {DEEP}, szukaj kontaktu",
            "dom.explore_for_form",
            [{"action": "explore_for_form", "intent": "contact"}],
            f"browser adapter: explore {DEEP} for contact form",
        ),
        (
            f"wejdź na {URL}, wpisz w pole: nlp2cmd i naciśnij enter",
            "dom.goto_and_type_and_press_enter",
            [{"action": "type", "selector": "__auto__", "text": "nlp2cmd"}, {"action": "press", "key": "Enter"}],
            f"browser adapter: goto {URL} and type 'nlp2cmd' and press Enter",
        ),
        (
            f"wejdź na {URL}, pobierz strony www",
            "dom.goto_and_extract_company_websites_deep",
            [{"action": "extract_company_websites_deep", "max_companies": 20}],
            "browser adapter: goto and extract company websites from profiles",
        ),
    ],
)
def test_action_sequences(text, action_id, actions, explanation):
    ir, payload = _generate(text)
    assert payload["actions"][0] == {"action": "goto", "url": payload["url"]}
    assert payload["actions"][1:] == actions
    assert (ir.action_id, ir.explanation) == (action_id, explanation)


def test_save_to_named_csv():
    ir, payload = _generate(f"wejdź na {URL}, zapisz do pliku wynik.csv")
    assert payload["actions"][-1] == {"action": "save_to_csv", "filename": "wynik.csv"}
    assert ir.params["save_filename"] == "wynik.csv"
    assert ir.explanation.endswith("and save to 'wynik.csv'")


def test_save_default_name_with_clipboard_and_print():
    _, payload = _generate(f"wejdź na {URL}, zapisz do pliku, skopiuj do schowka i wypisz")
    assert payload["actions"][-1] == {
        "action": "save_to_file",
        "filename": "example_com_data.txt",
        "also_copy": True,
        "also_print": True,
    }


def test_params_and_metadata_share_the_recorded_values():
    ir, _ = _generate(f"wejdź na {URL}, wyślij formularz, wpisz w pole: abc")
    assert ir.metadata == ir.params
    assert ir.params["type_text"] == "abc"
    assert ir.params["submit"] is True
