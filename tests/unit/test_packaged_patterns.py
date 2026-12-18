"""An installed nlp2cmd knows the same commands as the repository (PLF-154)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def installed(monkeypatch, tmp_path):
    """Pipeline that finds only the packaged data files."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("NLP2CMD_CONFIG_DIR", str(tmp_path))
    return RuleBasedPipeline()


@pytest.mark.parametrize(
    ("query", "command"),
    [
        ("działające procesy", "ps aux"),
        ("sprawdź miejsce na dysku", "df -h ."),
        ("docker ps", "docker ps"),
    ],
)
def test_command_works_outside_the_repository(installed, query, command):
    result = installed.process(query)
    assert result.success, result.errors
    assert result.command == command


def test_package_has_every_keyword_of_the_repository():
    repository = json.loads((ROOT / "data/patterns.json").read_text(encoding="utf-8"))
    package = json.loads((ROOT / "src/nlp2cmd/data/patterns.json").read_text(encoding="utf-8"))
    missing = [
        f"{domain}/{intent}: {word}"
        for domain, intents in repository.items()
        if isinstance(intents, dict)
        for intent, words in intents.items()
        for word in words
        if word.lower() not in {known.lower() for known in package.get(domain, {}).get(intent, [])}
    ]
    assert missing == []
