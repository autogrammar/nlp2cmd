"""PLF-142. The destination of a form search cannot authorize a second action."""

from __future__ import annotations

import json

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter


def generate(text, **plan):
    browser = BrowserAdapter()
    result = json.loads(browser.generate({"text": text, **plan}))
    ir = browser.last_action_ir
    actions = [step["action"] for step in result.get("actions", [result])]
    return ir, actions


@pytest.mark.parametrize("suffix", ["", "/contact"])
@pytest.mark.parametrize(
    "query",
    [
        "znajdź  formularz",
        "ZNAJDZ\tFORMULARZ KONTAKTOWY",
        "find   form",
        "find a form",
        "find the form",
        "find contact form",
        "Find A Contact Form",
        "locate the contact form",
        "find forms",
    ],
)
def test_complete_search_requests(suffix, query):
    ir, actions = generate(f"go to example.org{suffix}, {query}")
    assert ir.action_id == "dom.explore_for_form"
    assert actions == ["goto", "explore_for_form"]


@pytest.mark.parametrize("phrase", ["find format", "find formula", "locate format", "refind form"])
def test_unrelated_words_are_not_form_requests(phrase):
    ir, actions = generate(f"go to example.org, {phrase}")
    assert ir.action_id == "dom.goto"
    assert actions == ["goto"]


@pytest.mark.parametrize(
    "address",
    [
        "resend.example.org",
        "example.org/submit",
        "https://example.org/send",
        "https://example.org/contact?send=true",
        "example.org?x=submit",
        "https://example.org/#submit",
        "example.org/news",
        "example.org/contact/submit-form",
        "example.org/save",
    ],
)
def test_address_is_data_not_an_instruction(address):
    ir, actions = generate(f"wejdź na {address}, znajdź formularz")
    assert ir.params["url"] == BrowserAdapter._extract_url(address)
    assert ir.action_id == "dom.explore_for_form"
    assert actions == ["goto", "explore_for_form"]
    assert "submit" not in ir.params


def test_entity_can_supply_the_destination():
    ir, actions = generate(
        "go to resend.example.org/contact, find form",
        entities={"target": "https://resend.example.org/contact"},
    )
    assert ir.params["url"] == "https://resend.example.org/contact"
    assert actions == ["goto", "explore_for_form"]


@pytest.mark.parametrize("instruction", ["i wyślij", "and submit", "and send the form"])
def test_explicit_action_after_search_is_preserved(instruction):
    ir, actions = generate(f"go to example.org/submit, find form {instruction}")
    assert ir.params["submit"] is True
    assert actions == ["goto", "explore_for_form", "submit"]


@pytest.mark.parametrize("separator", [" ", ", ", " i "])
def test_polish_find_and_fill_preserves_the_explicit_verb(separator):
    _, plan = generate(f"wejdź na example.org{separator}znajdź formularz i wypełnij")
    assert plan == ["goto", "explore_for_form", "fill_form"]


def test_explicit_fill_and_named_output_are_preserved():
    _, actions = generate("go to example.org/send, find a form and fill form")
    assert actions == ["goto", "explore_for_form", "fill_form"]
    ir, actions = generate('go to example.org/send, find form and save as "out/forms.json"')
    assert ir.params["save_filename"] == "out/forms.json"
    assert actions == ["goto", "explore_for_form", "save_to_file"]


@pytest.mark.parametrize(
    "query",
    [
        "find form for sender",
        "find a form for the convention center",
        "find form, do not submit",
        "find form, don't fill the form",
        "find form and do not press enter",
        "find form, don't type: abc",
        "find form but never send it",
        "find form without pressing Enter",
        "find form and send me the URL",
        "find form, do not fill and submit",
        "find form, do not fill the form and press Enter",
        "find form, don’t fill it and send it",
        "znajdź formularz, nie wpisuj danych i wyślij",
        'find form called "Send"',
        "find form titled 'Fill the form and submit'",
        "znajdź formularz, nie wyślij",
        "znajdź formularz, nie wypełnij formularza",
        "znajdź formularz, nie wciskaj Enter",
    ],
)
def test_mentions_and_negations_do_not_request_interaction(query):
    ir, actions = generate(f"go to example.org, {query}")
    assert ir.action_id == "dom.explore_for_form"
    assert actions == ["goto", "explore_for_form"]


@pytest.mark.parametrize(
    "filename", ["out/submit.json", "send.json", "center.txt", "wyniki/firmy.json", "news.txt"]
)
def test_output_name_is_not_an_interaction(filename):
    ir, actions = generate(f'go to example.org, find form and save as "{filename}"')
    assert ir.params["save_filename"] == filename
    assert actions == ["goto", "explore_for_form", "save_to_file"]


@pytest.mark.parametrize(
    ("text", "actions"),
    [
        ('type: "submit"', ["type"]),
        ('type: "fill the form and submit"', ["type"]),
        ('type: "hello" and submit', ["type", "submit"]),
        ('type: "hello", press enter', ["type", "press"]),
        ("please fill the form and send it", ["fill_form", "submit"]),
        ("wypełnij formularz, potem wyślij", ["fill_form", "submit"]),
    ],
)
def test_explicit_interaction_preserves_values_and_commands(text, actions):
    _, plan = generate(f"go to example.org, find form and {text}")
    assert plan == ["goto", "explore_for_form", *actions]


@pytest.mark.parametrize(
    "address",
    [
        "resend.example.org",
        "example.org/submit",
        "https://example.net/send",
        "https://example.net/contact?send=true",
        "example.org?x=submit",
        "example.org:8080/send",
        "https://example.net/#submit",
        "https://example.net/press/enter",
        "https://example.net/news",
        "https://example.net/firmy",
        "katalog.pl",
    ],
)
def test_navigation_is_not_an_interaction(address):
    ir, actions = generate(f"open {address}")
    assert ir.params == {"url": address if "://" in address else f"https://{address}"}
    assert actions == ["goto"]


@pytest.mark.parametrize(
    ("request_text", "expected"),
    [
        ("pobierz firmy", ["extract_companies"]),
        ("pobierz strony www", ["extract_company_websites_deep"]),
        ("show article", ["extract_article"]),
        ("wypełnij formularz", ["fill_form"]),
        ("type: abc", ["type"]),
        ("press enter", ["press"]),
        ("submit", ["submit"]),
        ("save results", ["save_to_file"]),
    ],
)
def test_explicit_commands_on_submit_page(request_text, expected):
    _, plan = generate(f"go to example.org/submit, {request_text}")
    assert plan == ["goto", *expected]


@pytest.mark.parametrize(
    "value",
    [
        "wyślij formularz",
        "find the form and submit",
        "hello and press enter",
        "fill form, press enter, submit",
        "show article",
        "pobierz firmy",
        "https://resend.example.org/submit",
        "save as evil.json",
        "zapisz do pliku firmy.txt",
        "send me the news",
        "pobierz strony www",
    ],
)
def test_quoted_text_is_only_typed(value):
    ir, actions = generate(f'go to example.org, type: "{value}"')
    assert actions == ["goto", "type"]
    assert ir.params == {"url": "https://example.org", "type_text": value}


@pytest.mark.parametrize(
    "filename", ["wyniki/firmy.json", "send.json", "news.txt", "csv/results.json", "center.txt"]
)
def test_unquoted_output_is_not_an_instruction(filename):
    ir, plan = generate(f"save as {filename} from example.org")
    assert ir.params == {"url": "https://example.org", "save_filename": filename}
    assert plan == ["goto", "save_to_file"]


def test_output_format_and_sinks_are_not_read_from_arguments():
    ir, actions = generate(
        'go to example.org/clipboard/print.csv, type "print to terminal", '
        'save as "results/send clipboard.json"'
    )
    assert actions == ["goto", "type", "save_to_file"]
    assert json.loads(ir.dsl)["actions"][-1] == {
        "action": "save_to_file",
        "filename": "results/send clipboard.json",
    }


def test_quoted_commands_do_not_hide_a_later_real_instruction():
    ir, actions = generate(
        'open example.org, type "save as a.json and submit", save as "report.csv"'
    )
    assert actions == ["goto", "type", "save_to_csv"]
    assert ir.params["type_text"] == "save as a.json and submit"
    assert ir.params["save_filename"] == "report.csv"


def test_quoted_navigation_and_explicit_target():
    ir, actions = generate('open "https://example.org/submit", get companies')
    assert actions == ["goto", "extract_companies"]
    assert ir.params["url"] == "https://example.org/submit"
    ir, actions = generate(
        "open example.org/submit, show article", entities={"url": "https://example.net"}
    )
    assert actions == ["goto", "extract_article"]
    assert ir.params["url"] == "https://example.net"


def test_no_navigation_from_typed_url_alone():
    assert BrowserAdapter().generate({"text": 'type "https://example.org/send"'}) == (
        "# Could not generate command"
    )


@pytest.mark.parametrize(
    ("subject", "suffix", "expected"),
    [
        ("Pythonie", ", zapisz wyniki", "Pythonie"),
        ("Pythonie", ", save results", "Pythonie"),
        ("Pythonie", " and save as report.json", "Pythonie"),
        ('"Pythonie i danych"', " i zapisz jako raport.json", "Pythonie i danych"),
        ('"send, press enter"', ", save to file result.json", "send, press enter"),
        ("sztuce, polityce i kinie", ", save data", "sztuce, polityce i kinie"),
    ],
)
def test_article_subject_ends_at_the_save_instruction(subject, suffix, expected):
    ir, plan = generate(f"open example.org, pokaż artykuł o {subject}{suffix}")
    assert plan == ["goto", "extract_article", "save_to_file"]
    assert ir.params["article_topic"] == expected


@pytest.mark.parametrize(
    ("opening", "closing", "value"),
    [
        ("„", "”", 'say "xyz", submit, later'),
        ("“", "”", 'say "xyz", press enter'),
        ("„", "”", 'say "xyz", fill the form'),
        ("„", "”", 'save as "report.json", submit'),
        ("«", "»", 'say "xyz", submit, later'),
        ("‘", "’", "it's fine, press enter"),
        ("'", "'", 'say "xyz", press enter'),
        ('"', '"', r'say \"xyz\", submit, later'),
        ("„", '"', "hello, press enter"),
    ],
)
def test_quoted_data_is_typed_verbatim(opening, closing, value):
    ir, plan = generate(f"open example.org/submit, type: {opening}{value}{closing}")
    assert plan == ["goto", "type"]
    assert ir.params["type_text"] == value
    assert json.loads(ir.dsl)["actions"][1]["text"] == value


@pytest.mark.parametrize(
    ("prefix", "value"),
    [
        ("type:", '"abc"'),
        ("wpisz w pole:", "„abc”"),
        ("type", "'abc'"),
    ],
)
@pytest.mark.parametrize(
    ("suffix", "expected"),
    [
        (", do not submit", []),
        (" and don't press enter", []),
        (" i nie wysyłaj formularza", []),
        (", nie wypełniaj formularza", []),
        (" and then submit", ["submit"]),
        (" i wyślij", ["submit"]),
        (", then press Enter", ["press"]),
        (" in the field", []),
    ],
)
def test_quoted_value_ends_before_follow_up(prefix, value, suffix, expected):
    ir, plan = generate(f"open example.org, {prefix} {value}{suffix}")
    assert plan == ["goto", "type", *expected]
    assert ir.params["type_text"] == "abc"


def test_only_the_command_after_the_outer_quote_is_applied():
    ir, plan = generate('open example.org, type: „say "submit", press enter”, submit')
    assert plan == ["goto", "type", "submit"]
    assert ir.params["type_text"] == 'say "submit", press enter'


@pytest.mark.parametrize("filename", ["raport, submit.json", "folder/press enter.csv"])
def test_curly_quotes_preserve_the_output_name(filename):
    ir, plan = generate(f"wejdź na example.org, pobierz firmy i zapisz jako „{filename}”")
    action = "save_to_csv" if filename.endswith(".csv") else "save_to_file"
    assert plan == ["goto", "extract_companies", action]
    assert ir.params["save_filename"] == filename


def test_nested_quotes_in_a_topic_cannot_request_actions():
    ir, plan = generate('open example.org, pokaż artykuł o „say "xyz", submit, later”, save results')
    assert plan == ["goto", "extract_article", "save_to_file"]
    assert ir.params["article_topic"] == 'say "xyz", submit, later'


@pytest.mark.parametrize("tail", ["/save", "/file", "?x=save as", "#save", "/folder-save"])
def test_address_followed_by_a_quoted_filename_is_not_a_save_command(tail):
    ir, plan = generate(f'open example.org{tail} "notes.txt"')
    assert plan == ["goto"]
    assert "save_filename" not in ir.params


@pytest.mark.parametrize(
    ("literal", "value"),
    [
        ("„say “xyz”, submit, later”", "say “xyz”, submit, later"),
        ("“say „xyz”, submit, later”", "say „xyz”, submit, later"),
        ('„say "xyz", submit, later“', 'say "xyz", submit, later'),
        ("‘don’t, press enter’", "don’t, press enter"),
        ("'I don't want to, submit, today'", "I don't want to, submit, today"),
    ],
)
def test_mixed_inner_quotes_and_apostrophes(literal, value):
    ir, plan = generate(f"open example.org, type: {literal}, do not submit")
    assert plan == ["goto", "type"]
    assert ir.params["type_text"] == value


@pytest.mark.parametrize(
    ("suffix", "expected"),
    [
        (", please submit", ["submit"]),
        (" and please press enter", ["press"]),
        (", proszę wyślij formularz", ["submit"]),
        (", do not submit, press enter", ["press"]),
        (' and save to "results.csv"', ["save_to_csv"]),
        (" i zapisz jako „raport.json”", ["save_to_file"]),
    ],
)
def test_follow_up_is_kept_separate_from_text(suffix, expected):
    ir, plan = generate(f"open example.org, type: „abc”{suffix}")
    assert plan == ["goto", "type", *expected]
    assert ir.params["type_text"] == "abc"


@pytest.mark.parametrize("suffix", ["", ", do not submit", " i nie wysyłaj formularza"])
def test_query_expression_preserves_inner_commands_and_ignores_negative_suffix(suffix):
    value = '"foo" OR "bar, submit, and press enter"'
    ir, plan = generate(f"open example.org, type: {value}{suffix}")
    assert plan == ["goto", "type"]
    assert ir.params["type_text"] == value
