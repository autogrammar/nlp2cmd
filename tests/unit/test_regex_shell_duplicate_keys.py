"""Shell entity patterns that a duplicate dict key used to shadow (PLF-138)."""

import ast
from pathlib import Path

import pytest

from nlp2cmd.generation import regex
from nlp2cmd.generation.regex import RegexEntityExtractor


def test_shell_patterns_have_no_duplicate_keys():
    tree = ast.parse(Path(regex.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
            assert len(keys) == len(set(keys)), sorted({k for k in keys if keys.count(k) > 1})


def test_previous_first_patterns_still_lead():
    patterns = RegexEntityExtractor.SHELL_PATTERNS
    assert patterns["file"][0].startswith(r"(?:delete|remove|usuń|rm)")
    assert patterns["process_name"][:2] == [
        r'(?:proces|process)\s+[`"\']?(\w+)[`"\']?',
        r'(?:kill|zabij)\s+[`"\']?(\w+)[`"\']?',
    ]


@pytest.mark.parametrize(
    ("query", "entity", "expected"),
    [
        ("usuń plik notes.txt", "file", "notes.txt"),
        ("pokaż logi /var/log/syslog.log", "file", "/var/log/syslog.log"),
        ("show last 20 lines of file ./app/server.log", "file", "./app/server.log"),
        ("znajdź proces nginx", "process_name", "nginx"),
        ("ps aux | grep nginx", "process_name", "nginx"),
    ],
)
def test_shell_entities(query, entity, expected):
    entities = RegexEntityExtractor().extract(query, domain="shell").entities
    assert entities.get(entity) == expected
