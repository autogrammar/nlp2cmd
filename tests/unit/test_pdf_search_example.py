"""Regression tests for MockPolishPDFSearchLLM command rules."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/04_domain_specific/polish_llm_integration/example_pdf_search.py"


def _load():
    spec = importlib.util.spec_from_file_location("example_pdf_search_contract", EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "query,expected",
    [
        ("wszystkie faktury", "find . -name '*.pdf'"),
        ("duze megabajty", "find . -name '*.pdf' -size +1M"),
        ("plik 5 megabajtow", "find . -name '*.pdf' -size +5M"),
        ("z ostatniego miesiąca", "find . -name '*.pdf' -mtime -30"),
        ("z ostatnich dni", "find . -name '*.pdf' -mtime -7"),
        ("faktura vat", "find . -name '*faktura*.pdf'"),
        ("posortuj wyniki", "find . -name '*.pdf' | sort"),
        ("posortuj po rozmiarze", "find . -name '*.pdf' -size +1M"),
        ("10 największych", "find . -name '*.pdf' -exec ls -s {} \\; | sort -nr | head -10"),
        ("starsze niz rok", "find . -name '*.pdf' -mtime +365"),
        ("w /home/user", "find /home/user/Documents -name '*.pdf'"),
        ("policz liczbę", "find . -name '*.pdf' | wc -l"),
        ("bez reguły", "find . -name '*.pdf'"),
    ],
)
def test_pdf_search_command_rules(query, expected):
    module = _load()
    assert module.MockPolishPDFSearchLLM().generate_pdf_search_command(query)["command"] == expected


def test_rule_table_precedence_is_preserved():
    module = _load()
    mock = module.MockPolishPDFSearchLLM()
    assert mock.COMMAND_RULES[0][0] == ("wszystkie", "wszystkich")
    assert mock.COMMAND_RULES[-1][0] == ("liczbę", "policz")
    assert mock._get_command_for_query("wszystkie 5 megabajtow") == "find . -name '*.pdf'"
    assert mock._get_sort_command("rozmiar") == "find . -name '*.pdf' -exec ls -h {} \\; | sort -hr"
