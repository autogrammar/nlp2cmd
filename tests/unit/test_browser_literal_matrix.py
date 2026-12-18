"""PLF-142 and PLF-146. Check 5,688 browser plans without executing any of them."""

import json
from itertools import product

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter

SITES = (
    "example.com",
    "example.net/submit",
    "https://resend.example.org",
    "example.org/contact?send=y",
    "https://example.net/site#submit",
    "https://example.org/contact",
    "https://example.com:8443/path?q=send&submit=x",
    "example.net/press-enter",
    "submit.example.org",
)
INSTRUCTIONS = (
    ("wejdź na", "znajdź formularz", "wpisz w pole:"),
    ("go to", "find a contact form", "type:"),
)
SUFFIXES = (
    ("", ()),
    (", submit", ("submit",)),
    (" and submit the form", ("submit",)),
    (", wyślij formularz", ("submit",)),
    (" i wyslij", ("submit",)),
    (" and send it", ("submit",)),
    (", do not submit", ()),
    (" i nie wysyłaj formularza", ()),
    (", press enter", ("press",)),
    (", naciśnij Enter", ("press",)),
)
VALUES = (
    "submit",
    "find a contact form and submit",
    "wypełnij formularz i wyślij",
    "type: send.json, press enter",
    "https://example.org/contact?submit=true",
    'save as "report.json", submit',
    "get companies and submit",
    "pobierz firmy i wyślij formularz",
    "show article and submit",
    "do not submit",
)
QUOTES = (('"', '"'), ("'", "'"), ("„", "”"))
SOURCES = (
    ("pobierz firmy", "extract_companies"),
    ("get companies", "extract_companies"),
    ("show article", "extract_article"),
    ("find form", "explore_for_form"),
)
FILENAMES = (
    "send.json",
    "submit.txt",
    "folder/press.json",
    "output/submit.json",
    "reports/fill form and submit.json",
    "press enter, submit.json",
    "wyślij formularz.txt",
    "a/submit.csv",
)


def check_plan(browser, site, query, *expected):
    plan = json.loads(browser.generate({"text": query}))
    url = site if "://" in site else f"https://{site}"
    assert plan.get("url") == url, query
    actions = plan.get("actions", [])
    assert [step["action"] for step in actions] == ["goto", *expected], query
    assert actions[0]["url"] == url, query
    return actions


@pytest.mark.parametrize("site", SITES)
def test_search_only_follows_explicit_instructions(site):
    browser = BrowserAdapter()
    for (go, search, _), (suffix, extra) in product(INSTRUCTIONS, SUFFIXES):
        query = f"{go} {site}, {search}{suffix}"
        check_plan(browser, site, query, "explore_for_form", *extra)


@pytest.mark.parametrize("site", SITES)
def test_keep_quoted_text_and_follow_instructions_after_it(site):
    browser = BrowserAdapter()
    for value, (left, right) in product(VALUES, QUOTES):
        if left in value or right in value:
            continue  # This matrix uses unescaped delimiters.
        for (go, _, type_text), (suffix, extra) in product(INSTRUCTIONS, SUFFIXES):
            query = f"{go} {site}, {type_text} {left}{value}{right}{suffix}"
            actions = check_plan(browser, site, query, "type", *extra)
            assert actions[1]["text"] == value, query


@pytest.mark.parametrize("site", SITES)
def test_keep_the_filename_without_running_words_inside_it(site):
    browser = BrowserAdapter()
    for (source, action), filename in product(SOURCES, FILENAMES):
        query = f'go to {site}, {source} and save as "{filename}"'
        save = "save_to_csv" if filename.endswith(".csv") else "save_to_file"
        actions = check_plan(browser, site, query, action, save)
        assert actions[-1]["filename"] == filename, query
