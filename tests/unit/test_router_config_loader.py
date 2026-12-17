"""Characterization tests for DecisionRouter._load_config_from_data."""

from __future__ import annotations

import json
from pathlib import Path

import nlp2cmd.router as router_module
import pytest

from nlp2cmd.router import DecisionRouter, RouterConfig


def _router() -> DecisionRouter:
    return DecisionRouter(config=RouterConfig())


def _write_config(tmp_path: Path, payload: object) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "router_config.json").write_text(
        json.dumps(payload), encoding="utf-8"
    )


def test_valid_config_updates_lists_thresholds_and_mappings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    _write_config(
        tmp_path,
        {
            "simple_intents": ["get", "  ", 1, " list ", None],
            "complex_intents": ["audit", "", 3, " refactor "],
            "multi_step_keywords": ["then", " ", 5, " next "],
            "complex_keywords": ["compare", "", 2, " trend "],
            "entity_threshold": 9,
            "confidence_threshold": 0.75,
            "intent_action_map": {
                " custom ": " action ",
                "": "x",
                "bad": 3,
                "t2": " ",
                "t3": "ok",
            },
        },
    )
    router = _router()

    router._load_config_from_data()

    assert router.config.simple_intents == ["get", " list "]
    assert router.config.complex_intents == ["audit", " refactor "]
    assert router.config.multi_step_keywords == ["then", " next "]
    assert router.config.complex_keywords == ["compare", " trend "]
    assert router.config.entity_threshold == 9
    assert router.config.confidence_threshold == 0.75
    assert router._intent_action_map["select"] == "sql_select"
    assert router._intent_action_map["custom"] == "action"
    assert router._intent_action_map["t3"] == "ok"
    assert "" not in router._intent_action_map
    assert "bad" not in router._intent_action_map
    assert "t2" not in router._intent_action_map


def test_invalid_field_types_leave_defaults_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    _write_config(
        tmp_path,
        {
            "simple_intents": "select",
            "complex_intents": {},
            "multi_step_keywords": None,
            "complex_keywords": 42,
            "entity_threshold": "7",
            "confidence_threshold": "0.5",
            "intent_action_map": [],
        },
    )
    router = _router()
    baseline = _router()

    router._load_config_from_data()

    assert router.config == RouterConfig()
    assert router._intent_action_map == baseline._intent_action_map


def test_threshold_boundaries_and_partial_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    router = _router()

    _write_config(
        tmp_path,
        {"entity_threshold": 0, "confidence_threshold": -0.1},
    )
    router._load_config_from_data()
    assert router.config.entity_threshold == 5
    assert router.config.confidence_threshold == 0.6

    _write_config(
        tmp_path,
        {"entity_threshold": 3.5, "confidence_threshold": 1.1},
    )
    router._load_config_from_data()
    assert router.config.entity_threshold == 5
    assert router.config.confidence_threshold == 0.6

    _write_config(
        tmp_path,
        {"entity_threshold": 1, "confidence_threshold": 0},
    )
    router._load_config_from_data()
    assert router.config.entity_threshold == 1
    assert router.config.confidence_threshold == 0.0

    _write_config(
        tmp_path,
        {"entity_threshold": 7, "confidence_threshold": 1},
    )
    router._load_config_from_data()
    assert router.config.entity_threshold == 7
    assert router.config.confidence_threshold == 1.0


def test_invalid_json_and_non_dict_json_are_ignored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    router = _router()

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "router_config.json").write_text("{not json", encoding="utf-8")
    router._load_config_from_data()
    assert router.config == RouterConfig()

    _write_config(tmp_path, ["not", "a", "dict"])
    router._load_config_from_data()
    assert router.config == RouterConfig()

    _write_config(tmp_path, None)
    router._load_config_from_data()
    assert router.config == RouterConfig()


def test_no_candidate_file_leaves_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _router()
    monkeypatch.setattr(router_module.Path, "exists", lambda self: False)

    router._load_config_from_data()

    assert router.config == RouterConfig()


def test_existing_candidate_that_is_not_a_file_is_skipped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _router()
    monkeypatch.setattr(router_module.Path, "exists", lambda self: True)
    monkeypatch.setattr(router_module.Path, "is_file", lambda self: False)

    router._load_config_from_data()

    assert router.config == RouterConfig()


def test_read_failure_leaves_defaults(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    _write_config(tmp_path, {"entity_threshold": 9})
    router = _router()

    def _raise(_self: Path, *args: object, **kwargs: object) -> str:
        raise OSError("read failed")

    monkeypatch.setattr(router_module.Path, "read_text", _raise)

    router._load_config_from_data()

    assert router.config == RouterConfig()


def test_empty_intent_action_map_keeps_defaults(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    _write_config(tmp_path, {"intent_action_map": {" ": "x", "k": ""}})
    router = _router()
    baseline = _router()

    router._load_config_from_data()

    assert router._intent_action_map == baseline._intent_action_map