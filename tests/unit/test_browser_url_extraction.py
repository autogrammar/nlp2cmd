"""The output file name is not the address to open (PLF-147)."""

from __future__ import annotations

import pytest

from nlp2cmd.adapters.browser import BrowserAdapter


@pytest.mark.parametrize(
    ("text", "url"),
    [
        ("zapisz do pliku firmy.txt artykuł z example.com", "https://example.com"),
        ('zapisz jako "firmy.json" firmy z katalog.pl/firmy', "https://katalog.pl/firmy"),
        ("save as out.csv the companies from example.org", "https://example.org"),
        # the usual order and plain addresses keep working
        ("pobierz firmy z katalog.pl i zapisz do pliku firmy.txt", "https://katalog.pl"),
        ("open example.org/path", "https://example.org/path"),
        ("zapisz do pliku firmy.txt dane z http://example.com/a", "http://example.com/a"),
    ],
)
def test_address_is_found_next_to_an_output_file(text, url):
    assert BrowserAdapter._extract_url(text) == url


def test_output_file_alone_gives_no_address():
    adapter = BrowserAdapter()
    assert BrowserAdapter._extract_url("zapisz do pliku firmy.txt") is None
    assert adapter.generate({"text": "zapisz do pliku firmy.txt"}) == "# Could not generate command"


def test_plan_opens_the_site_and_saves_the_file():
    adapter = BrowserAdapter()
    adapter.generate({"text": "zapisz do pliku firmy.txt artykuł z example.com"})
    params = adapter.last_action_ir.params
    assert (params["url"], params["save_filename"]) == ("https://example.com", "firmy.txt")
