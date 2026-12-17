"""Characterization tests for RegexEntityExtractor._post_process."""

from __future__ import annotations

import pytest

from nlp2cmd.generation.regex import RegexEntityExtractor


def _post(
    entities: dict[str, object], domain: str, text_lower: str = ""
) -> dict[str, object]:
    return RegexEntityExtractor.__new__(RegexEntityExtractor)._post_process(
        entities, domain, text_lower
    )


def test_sql_filters_ordering_grouping_and_defaults() -> None:
    entities = {
        "where_field": "age",
        "where_value": "18",
        "order_by": "name",
        "group_by": "team",
    }
    result = _post(entities, "sql")

    assert result is not entities
    assert entities == {
        "where_field": "age",
        "where_value": "18",
        "order_by": "name",
        "group_by": "team",
    }
    assert result == {
        "where_field": "age",
        "where_value": "18",
        "order_by": "name",
        "group_by": "team",
        "filters": [{"field": "age", "operator": "=", "value": "18"}],
        "ordering": [{"field": "name", "direction": "ASC"}],
        "grouping": ["team"],
    }


def test_sql_where_filter_requires_both_fields() -> None:
    assert _post({"where_field": "age"}, "sql") == {"where_field": "age"}
    assert _post({"where_value": "18"}, "sql") == {"where_value": "18"}


def test_sql_ordering_uses_explicit_direction() -> None:
    result = _post({"order_by": "created", "order_direction": "DESC"}, "sql")

    assert result["ordering"] == [{"field": "created", "direction": "DESC"}]


@pytest.mark.parametrize(
    ("raw", "canonical", "function"),
    [
        ("policz", "count", "COUNT"),
        ("COUNT", "count", "COUNT"),
        ("zsumuj", "sum", "SUM"),
        ("sum", "sum", "SUM"),
        ("średnia", "avg", "AVG"),
        ("avg", "avg", "AVG"),
        ("min", "min", "MIN"),
        ("max", "max", "MAX"),
        ("unknown", "count", "COUNT"),
    ],
)
def test_sql_aggregation_mappings(raw: str, canonical: str, function: str) -> None:
    result = _post({"aggregation": raw}, "sql")

    assert result["aggregation"] == canonical
    assert result["aggregations"] == [{"function": function, "field": "*"}]


def test_shell_filename_maps_to_file_and_file_wins() -> None:
    assert _post({"filename": "report.txt"}, "shell") == {
        "filename": "report.txt",
        "file": "report.txt",
    }
    assert _post({"filename": "report.txt", "file": "keep.txt"}, "shell") == {
        "filename": "report.txt",
        "file": "keep.txt",
    }
    assert _post({"filename": ""}, "shell") == {"filename": ""}


@pytest.mark.parametrize(
    "text",
    [
        "show list user folders",
        "pokaż listę użytkownik foldery",
        "list user folders",
        "show user folders",
    ],
)
def test_shell_user_folders_text_forces_home(text: str) -> None:
    result = _post({}, "shell", text)

    assert result == {"path": "$HOME"}


@pytest.mark.parametrize("path", ["pliki użytkownika", "user pliki", "pliki usera"])
def test_shell_user_files_path_becomes_home(path: str) -> None:
    assert _post({"path": path}, "shell") == {"path": "$HOME"}


@pytest.mark.parametrize(
    "path", ["foldery użytkownika", "user foldery", "foldery usera"]
)
def test_shell_user_folders_path_becomes_home(path: str) -> None:
    assert _post({"path": path}, "shell") == {"path": "$HOME"}


def test_shell_folder_text_and_plain_path_are_preserved() -> None:
    assert _post({"path": "/var/log"}, "shell", "folderze użytkownika") == {
        "path": "$HOME"
    }
    assert _post({"path": "/var/log"}, "shell", "show logs") == {"path": "/var/log"}
    assert _post({"path": "~/docs"}, "shell") == {"path": "$HOME/docs"}


def test_shell_missing_path_defaults_to_dot_or_home() -> None:
    assert _post({}, "shell", "show files") == {"path": "."}
    assert _post({}, "shell", "folderze użytkownika") == {"path": "$HOME"}
    assert _post({}, "shell", "katalogu użytkownika") == {"path": "$HOME"}
    assert _post({}, "shell", "user folders") == {"path": "$HOME"}


def test_shell_size_dict_is_normalized_and_preserved_when_invalid() -> None:
    assert _post(
        {"path": "/var", "size": {"value": 100, "unit": "mb"}}, "shell"
    ) == {
        "path": "/var",
        "size": "100MB",
        "size_parsed": {"value": 100, "unit": "mb"},
    }
    assert _post({"path": "/var", "size": {"value": 100}}, "shell") == {
        "path": "/var",
        "size": {"value": 100},
    }
    assert _post({"path": "/var", "size": "100MB"}, "shell") == {
        "path": "/var",
        "size": "100MB",
    }


def test_shell_file_pattern_builds_glob() -> None:
    assert _post({"path": "/var", "file_pattern": "txt"}, "shell") == {
        "path": "/var",
        "file_pattern": "txt",
        "pattern": "*.txt",
    }


def test_shell_empty_path_falls_back_to_default() -> None:
    assert _post({"path": ""}, "shell", "show files") == {"path": "."}
    assert _post({"path": "", "file": "x"}, "shell", "") == {"path": "", "file": "x"}


def test_docker_strips_container_and_image_quotes() -> None:
    assert _post({"container": "`api`", "image": '"nginx:1"'}, "docker") == {
        "container": "api",
        "image": "nginx:1",
    }
    assert _post({}, "docker") == {}


@pytest.mark.parametrize(
    ("raw", "normalized"),
    [
        ("pody", "pods"),
        ("pod", "pods"),
        ("POD", "pods"),
        ("deploymenty", "deployments"),
        ("serwisy", "services"),
        ("serwis", "services"),
        ("configmap", "configmap"),
    ],
)
def test_kubernetes_resource_type_mapping(raw: str, normalized: str) -> None:
    assert _post({"resource_type": raw}, "kubernetes") == {
        "resource_type": normalized
    }


def test_kubernetes_without_resource_type_is_unchanged() -> None:
    assert _post({"namespace": "default"}, "kubernetes") == {
        "namespace": "default"
    }


def test_unknown_domain_returns_copy_without_mutation() -> None:
    entities = {"a": 1, "nested": {"b": 2}}
    result = _post(entities, "other")

    assert result == entities
    assert result is not entities
    assert result["nested"] is entities["nested"]