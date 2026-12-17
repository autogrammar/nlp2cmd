"""Regression tests for the example NLCommandParser intent table."""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/03_integrations/web_development/nl_command_parser.py"
EXAMPLE_DIR = EXAMPLE.parent


def _load_parser(monkeypatch):
    monkeypatch.syspath_prepend(str(EXAMPLE_DIR))
    for name, attrs in {
        "nlp2cmd": {},
        "nlp2cmd.core": {"NLP2CMD": object, "LLMBackend": object},
        "nlp2cmd.generation": {},
        "nlp2cmd.generation.llm_simple": {"LiteLLMClient": object},
        "nlp2cmd.adapters": {},
        "nlp2cmd.adapters.shell": {"ShellAdapter": object},
        "nlp2cmd.adapters.docker": {"DockerAdapter": object},
        "nlp2cmd.adapters.kubernetes": {"KubernetesAdapter": object},
    }.items():
        module = types.ModuleType(name)
        for key, value in attrs.items():
            setattr(module, key, value)
        monkeypatch.setitem(sys.modules, name, module)
    spec = importlib.util.spec_from_file_location("nl_command_parser_example", EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "text,expected",
    [
        ("uruchom serwis czatu", "deploy"),
        ("skonfiguruj klienta email", "configure"),
        ("skaluj do trzech instancji", "scale"),
        ("pokaż status usługi", "status"),
        ("pokaż logi aplikacji", "status"),
        ("testuj połączenie", "configure"),
        ("monitoruj zużycie zasobów", "monitor"),
        ("restartuj serwer", "deploy"),
        ("zatrzymaj usługę", "stop"),
        ("coś nieznanego", "unknown"),
    ],
)
def test_detect_intent_matches_original_precedence(monkeypatch, text, expected):
    parser = _load_parser(monkeypatch).NLCommandParser()
    assert parser._detect_intent(text) == expected


def test_pattern_table_keeps_order_and_priority(monkeypatch):
    parser = _load_parser(monkeypatch).NLCommandParser()
    assert parser.INTENT_PATTERNS[0] == ("deploy", parser.DEPLOY_PATTERNS)
    assert parser.INTENT_PATTERNS[-1] == ("stop", parser.STOP_PATTERNS)
    assert all(intent and patterns for intent, patterns in parser.INTENT_PATTERNS)
    assert parser._detect_intent("uruchom i zatrzymaj") == "deploy"
