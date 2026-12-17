"""Characterization tests for TemplateGenerator._prepare_sql_entities."""

from __future__ import annotations

import pytest

from nlp2cmd.generation.template_generator import TemplateGenerator


def _prepare(
    entities: dict[str, object], intent: str = "select"
) -> dict[str, object]:
    return TemplateGenerator.__new__(TemplateGenerator)._prepare_sql_entities(
        intent, entities
    )


def test_missing_columns_defaults_to_star_and_clauses_empty() -> None:
    assert _prepare({}, intent="update") == {
        "columns": "*",
        "where": "",
        "order": "",
        "limit": "",
    }


@pytest.mark.parametrize(
    ("columns", "expected"),
    [
        (["id", "name"], "id, name"),
        ("name, email", "name, email"),
        (None, "*"),
        (123, "*"),
        ([], ""),
    ],
)
def test_columns_normalization(columns: object, expected: str) -> None:
    result = _prepare({"columns": columns}, intent="update")

    assert result["columns"] == expected


def test_prepare_copies_input_and_keeps_other_entities() -> None:
    entities = {"table": "users", "columns": ["id", "name"], "filters": []}

    result = _prepare(entities, intent="update")

    assert result is not entities
    assert entities == {
        "table": "users",
        "columns": ["id", "name"],
        "filters": [],
    }
    assert result == {
        "table": "users",
        "columns": "id, name",
        "where": "",
        "order": "",
        "limit": "",
    }


def test_filters_and_ordering_aliases_are_promoted_and_popped() -> None:
    result = _prepare(
        {
            "filters": {"active": 1},
            "ordering": [{"field": "name", "direction": "desc"}],
        },
        intent="update",
    )

    assert "filters" not in result
    assert "ordering" not in result
    assert result["where"] == " WHERE active = 1"
    assert result["order"] == " ORDER BY name DESC"


def test_existing_where_and_order_win_over_aliases() -> None:
    result = _prepare(
        {
            "filters": {"ignored": "x"},
            "where": "id = 1",
            "ordering": ["ignored"],
            "order": "name",
        },
        intent="update",
    )

    assert result["filters"] == {"ignored": "x"}
    assert result["ordering"] == ["ignored"]
    assert result["where"] == " WHERE id = 1"
    assert result["order"] == " ORDER BY name"


def test_where_list_formats_dict_filters_and_ignores_non_dicts() -> None:
    result = _prepare(
        {
            "where": [
                {"field": "age", "operator": ">", "value": 18},
                {"field": "name", "value": "Alice"},
                "ignored",
            ]
        },
        intent="update",
    )

    assert result["where"] == " WHERE age > 18 AND name = 'Alice'"
    assert _prepare({"where": []}, intent="update")["where"] == ""
    assert _prepare({"where": ["ignored"]}, intent="update")["where"] == ""


def test_where_dict_quotes_only_strings() -> None:
    result = _prepare({"where": {"name": "Alice", "age": 30}}, intent="update")

    assert result["where"] == " WHERE name = 'Alice' AND age = 30"
    assert _prepare({"where": {}}, intent="update")["where"] == ""


def test_where_string_is_preserved_and_blank_or_non_string_is_empty() -> None:
    assert (
        _prepare({"where": " age > 1 "}, intent="update")["where"]
        == " WHERE  age > 1 "
    )
    assert _prepare({"where": "   "}, intent="update")["where"] == ""
    assert _prepare({"where": 42}, intent="update")["where"] == ""


def test_order_list_supports_dicts_defaults_and_strings() -> None:
    result = _prepare(
        {
            "order": [
                {"field": "name", "direction": "desc"},
                "id",
                {"direction": "asc"},
                {"field": "x"},
            ]
        },
        intent="update",
    )

    assert result["order"] == " ORDER BY name DESC, id, id ASC, x ASC"
    assert (
        _prepare({"order": ["a", "b"]}, intent="update")["order"]
        == " ORDER BY a, b"
    )
    assert _prepare({"order": []}, intent="update")["order"] == ""


def test_order_dict_and_string_forms() -> None:
    assert (
        _prepare(
            {"order": {"column": "name", "direction": "desc"}}, intent="update"
        )["order"]
        == " ORDER BY name DESC"
    )
    assert (
        _prepare({"order": {"direction": "asc"}}, intent="update")["order"]
        == " ORDER BY id ASC"
    )
    assert (
        _prepare({"order": {}}, intent="update")["order"] == " ORDER BY id ASC"
    )
    assert (
        _prepare({"order": "name desc"}, intent="update")["order"]
        == " ORDER BY name desc"
    )
    assert _prepare({"order": "   "}, intent="update")["order"] == ""
    assert _prepare({"order": 42}, intent="update")["order"] == ""


@pytest.mark.parametrize(
    ("limit", "expected"),
    [
        (10, " LIMIT 10"),
        ("25", " LIMIT 25"),
        ("0", " LIMIT 0"),
        ("10.5", ""),
        (-1, ""),
        (True, ""),
        (10.0, ""),
        (None, ""),
    ],
)
def test_limit_only_accepts_digit_int_or_string(limit: object, expected: str) -> None:
    assert _prepare({"limit": limit}, intent="update")["limit"] == expected


@pytest.mark.parametrize(
    ("aggregation", "function"),
    [
        ("count", "COUNT"),
        ("policz", "COUNT"),
        ("COUNT", "COUNT"),
        ("sum", "SUM"),
        ("zsumuj", "SUM"),
        ("avg", "AVG"),
        ("średnia", "AVG"),
        ("min", "MIN"),
        ("max", "MAX"),
        ("unknown", "COUNT"),
    ],
)
def test_select_aggregation_maps_to_sql_function(
    aggregation: str, function: str
) -> None:
    result = _prepare(
        {"columns": ["id", "name"], "aggregation": aggregation}, intent="select"
    )

    assert result["columns"] == f"{function}(id, name)"
    assert result["aggregation"] == aggregation


def test_select_aggregation_defaults_to_star_column() -> None:
    result = _prepare({"aggregation": "count"}, intent="select")

    assert result["columns"] == "COUNT(*)"


def test_aggregation_is_not_applied_outside_select() -> None:
    result = _prepare(
        {"columns": ["id"], "aggregation": "count"}, intent="insert"
    )

    assert result["columns"] == "id"
    assert result["aggregation"] == "count"


def test_all_clauses_are_combined_in_result() -> None:
    result = _prepare(
        {
            "columns": ["id", "name"],
            "filters": [{"field": "active", "value": 1}],
            "ordering": [{"field": "name", "direction": "desc"}],
            "limit": "5",
            "aggregation": "max",
        },
        intent="select",
    )

    assert result == {
        "columns": "MAX(id, name)",
        "limit": " LIMIT 5",
        "where": " WHERE active = 1",
        "order": " ORDER BY name DESC",
        "aggregation": "max",
    }