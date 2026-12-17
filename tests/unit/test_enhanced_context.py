"""Characterization tests for EnhancedContextDetector._extract_entities."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from nlp2cmd.generation import enhanced_context as ec


class _Subtree:
    def __init__(self, label: str, leaves: list[tuple[str, str]]) -> None:
        self._label = label
        self._leaves = leaves

    def label(self) -> str:
        return self._label

    def leaves(self) -> list[tuple[str, str]]:
        return self._leaves


class _Sentiment:
    polarity = 0.25
    subjectivity = 0.75


class _Blob:
    sentiment = _Sentiment()
    noun_phrases = ["dns domain"]


class _RegexExtractor:
    calls: list[tuple[str, str]] = []
    entities: dict[str, object] = {}
    error: Exception | None = None

    def extract(self, text: str, domain: str) -> SimpleNamespace:
        _RegexExtractor.calls.append((text, domain))
        if _RegexExtractor.error is not None:
            raise _RegexExtractor.error
        return SimpleNamespace(entities=dict(_RegexExtractor.entities))


@pytest.fixture(autouse=True)
def _isolate_optional_backends(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "LANGDETECT_AVAILABLE", False)
    monkeypatch.setattr(ec, "NLTK_AVAILABLE", False)
    monkeypatch.setattr(ec, "TEXTBLOB_AVAILABLE", False)
    from nlp2cmd.generation import regex as regex_module

    _RegexExtractor.calls = []
    _RegexExtractor.entities = {}
    _RegexExtractor.error = None
    monkeypatch.setattr(regex_module, "RegexEntityExtractor", _RegexExtractor)


def _detector() -> ec.EnhancedContextDetector:
    return ec.EnhancedContextDetector.__new__(ec.EnhancedContextDetector)


def test_extract_entities_empty_without_optional_backends() -> None:
    assert _detector()._extract_entities("show dns") == {}
    assert _RegexExtractor.calls == [("show dns", "shell")]


def test_language_detection_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "LANGDETECT_AVAILABLE", True)
    monkeypatch.setattr(ec, "detect", lambda text: "en", raising=False)

    assert _detector()._extract_entities("hello") == {"language": "en"}


def test_language_detection_failure_marks_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "LANGDETECT_AVAILABLE", True)

    def fail(_: str) -> str:
        raise RuntimeError("no language")

    monkeypatch.setattr(ec, "detect", fail, raising=False)

    assert _detector()._extract_entities("???") == {"language": "unknown"}


def test_nltk_entities_keywords_and_named_entity(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "NLTK_AVAILABLE", True)
    monkeypatch.setattr(ec, "word_tokenize", lambda text: ["show", "user", "Anna"], raising=False)
    monkeypatch.setattr(
        ec,
        "pos_tag",
        lambda tokens: [("show", "VB"), ("user", "NN"), ("Anna", "NNP")],
        raising=False,
    )
    monkeypatch.setattr(
        ec,
        "ne_chunk",
        lambda tags: [_Subtree("PERSON", [("Anna", "NNP")])],
        raising=False,
    )

    assert _detector()._extract_entities("show user Anna") == {
        "named_entities": [{"type": "PERSON", "name": "Anna"}],
        "keywords": ["show", "user", "Anna"],
        "user": "Anna",
    }


def test_nltk_user_defaults_to_current_without_proper_noun(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "NLTK_AVAILABLE", True)
    monkeypatch.setattr(ec, "word_tokenize", lambda text: ["user", "files"], raising=False)
    monkeypatch.setattr(
        ec,
        "pos_tag",
        lambda tokens: [("user", "NN"), ("files", "NNS")],
        raising=False,
    )
    monkeypatch.setattr(ec, "ne_chunk", lambda tags: [], raising=False)

    assert _detector()._extract_entities("user files") == {
        "named_entities": [],
        "keywords": ["user", "files"],
        "user": "current",
    }


def test_nltk_failure_is_printed_and_skipped(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(ec, "NLTK_AVAILABLE", True)

    def fail(_: str) -> list[str]:
        raise RuntimeError("boom")

    monkeypatch.setattr(ec, "word_tokenize", fail, raising=False)

    assert _detector()._extract_entities("x") == {}
    assert "NLTK entity extraction failed: boom" in capsys.readouterr().out


def test_textblob_sentiment_and_noun_phrases(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "TEXTBLOB_AVAILABLE", True)
    monkeypatch.setattr(ec, "TextBlob", lambda text: _Blob(), raising=False)

    assert _detector()._extract_entities("dns domain") == {
        "sentiment": {"polarity": 0.25, "subjectivity": 0.75},
        "noun_phrases": ["dns domain"],
    }


def test_textblob_failure_is_printed_and_skipped(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(ec, "TEXTBLOB_AVAILABLE", True)

    def fail(_: str) -> _Blob:
        raise RuntimeError("textblob down")

    monkeypatch.setattr(ec, "TextBlob", fail, raising=False)

    assert _detector()._extract_entities("x") == {}
    assert "TextBlob analysis failed: textblob down" in capsys.readouterr().out


def test_regex_entities_merge_without_overwriting_existing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ec, "LANGDETECT_AVAILABLE", True)
    monkeypatch.setattr(ec, "detect", lambda text: "pl", raising=False)
    _RegexExtractor.entities = {"language": "en", "table": "users", "path": "/tmp"}

    assert _detector()._extract_entities("pokaż tabelę users") == {
        "language": "pl",
        "table": "users",
        "path": "/tmp",
    }


def test_regex_failure_is_printed_and_skipped(capsys: pytest.CaptureFixture[str]) -> None:
    _RegexExtractor.error = RuntimeError("bad regex")

    assert _detector()._extract_entities("x") == {}
    assert "Regex entity extraction failed: bad regex" in capsys.readouterr().out