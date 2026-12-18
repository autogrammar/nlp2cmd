"""Typo tolerance that remains after the enhanced context removal (PLF-153).

The earlier version only printed the enhanced detector results and had no
assertion. The typo correction that remains lives in nlp2cmd.nlp.normalizer and
in the rule-based pipeline built on it.
"""

from __future__ import annotations

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline
from nlp2cmd.nlp.normalizer import correct_typos


@pytest.mark.parametrize(
    ("query", "expected_text", "expected_corrections"),
    [
        ("doker ps", "docker ps", {"doker": "docker"}),
        ("kubctl get pods", "kubectl get pods", {"kubctl": "kubectl"}),
        ("gti status", "git status", {"gti": "git"}),
        ("pokaz pliki", "pokaż pliki", {"pokaz": "pokaż"}),
        ("znajdz pliki", "znajdź pliki", {"znajdz": "znajdź"}),
        ("usun plik a.txt", "usuń plik a.txt", {"usun": "usuń"}),
    ],
)
def test_known_typos_are_corrected(
    query: str,
    expected_text: str,
    expected_corrections: dict[str, str],
) -> None:
    text, corrections = correct_typos(query)
    assert text == expected_text
    assert corrections == expected_corrections


@pytest.mark.parametrize(
    ("query", "expected_command"),
    [
        ("doker ps", "docker ps"),
        ("dokcer images", "docker images"),
        ("doker run nginx", "docker run nginx"),
        ("pokaz pliki", "ls -la ."),
        ("znajdz pliki", "find ."),
        ("usun plik a.txt", "rm a.txt"),
    ],
)
def test_the_pipeline_handles_typos(query: str, expected_command: str) -> None:
    assert RuleBasedPipeline().process(query).command == expected_command
