"""Text typed by browser plans (PLF-141)."""

from __future__ import annotations

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter


def _params(text):
    adapter = BrowserAdapter()
    adapter.generate({"text": text})
    return adapter.last_action_ir.params


@pytest.mark.parametrize(
    ("request_text", "typed"),
    [
        ("wpisz w pole: abc, naciśnij enter", "abc"),
        ("wpisz w pole: abc, wyślij formularz", "abc"),
        ("wpisz w pole: abc i wyślij", "abc"),
        ("wpisz w pole: abc, zapisz do pliku wynik.txt", "abc"),
        ("wpisz w pole: abc, skopiuj do schowka", "abc"),
        ("type: hello, press enter", "hello"),
        ("type: hello and submit", "hello"),
        ("type hello, then press enter", "hello"),
        ('type "report.pdf" and press enter', "report.pdf"),
        ('wpisz "abc, wyślij" i naciśnij enter', "abc, wyślij"),
    ],
)
def test_following_instructions_are_not_typed(request_text, typed):
    assert _params(f"go to x.com, {request_text}")["type_text"] == typed


@pytest.mark.parametrize(
    "typed",
    [
        "Kraków, Polska",
        "Hello, send me the price list",
        "chleb i masło",
        "rock and roll",
        '"foo" OR "bar"',
        "it's fine",
    ],
)
def test_text_with_commas_and_conjunctions_is_kept(typed):
    assert _params(f"go to x.com and type {typed}")["type_text"] == typed


def test_following_instructions_still_become_actions():
    params = _params("go to x.com, type: hello, press enter, submit")
    assert (params["type_text"], params["press_key"], params["submit"]) == ("hello", "Enter", True)
