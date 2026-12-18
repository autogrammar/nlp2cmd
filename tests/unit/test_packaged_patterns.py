"""An installed nlp2cmd knows the same commands as the repository (PLF-154)."""

from __future__ import annotations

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


@pytest.mark.parametrize("name", ["patterns.json", "templates.json"])
def test_the_package_has_the_only_copy(name):
    """A file in data/ would silently override the package inside the repository."""
    assert (ROOT / "src/nlp2cmd/data" / name).is_file()
    assert not (ROOT / "data" / name).exists()
