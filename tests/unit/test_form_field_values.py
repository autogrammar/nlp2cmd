"""Each form field receives only its own value (PLF-178)."""

import json

import pytest

from nlp2cmd.web_schema.form_data_loader import FormDataLoader

KINDS = "name lastname email phone message subject company address city website consent".split()
VALUES = {f"FORM_{kind.upper()}": kind for kind in KINDS}


@pytest.fixture
def loader(tmp_path, monkeypatch):
    """A loader with the packaged schema that finds no data of the user."""
    monkeypatch.chdir(tmp_path)
    loader = FormDataLoader()
    loader._env_data, loader._json_data = dict(VALUES), {}
    loader._field_values = {}
    loader._build_field_values()
    return loader


@pytest.mark.parametrize(
    ("attributes", "expected"),
    [
        ({"field_name": "name"}, "name"),
        ({"field_name": "fullName"}, "name"),
        ({"field_name": "fullname"}, "name"),
        ({"field_label": "Imię i nazwisko *"}, "name"),
        ({"field_label": "Last name"}, "lastname"),
        ({"field_label": "Nazwa firmy"}, "company"),
        ({"field_label": "Company name"}, "company"),
        ({"field_name": "company", "field_id": "c"}, "company"),
        ({"field_name": "field-name-3", "field_label": "Twoja firma"}, "company"),
        ({"field_label": "Adres firmy"}, "address"),
        ({"field_label": "Adres strony WWW"}, "website"),
        ({"field_label": "Email address"}, "email"),
        ({"field_name": "contactEmail"}, "email"),
        ({"field_label": "Twój adres e-mail"}, "email"),
        ({"field_label": "Temat wiadomości"}, "subject"),
        ({"field_label": "Treść wiadomości"}, "message"),
        ({"field_placeholder": "Podaj numer telefonu"}, "phone"),
        ({"field_name": "phoneNumber"}, "phone"),
        ({"field_name": "x1", "field_type": "tel"}, "phone"),
        ({"field_name": "x1", "field_label": "Kontakt", "field_type": "email"}, "email"),
        ({"field_label": "Akceptuję regulamin", "field_type": "checkbox"}, "consent"),
        # Unknown fields stay empty
        ({"field_id": "c"}, None),
        ({"field_name": "t"}, None),
        ({"field_name": "username"}, None),
        ({"field_label": "Termin"}, None),
        ({"field_name": "---"}, None),
        ({}, None),
    ],
)
def test_the_value_of_a_field(loader, attributes, expected):
    assert loader.get_value_for_field(**attributes) == expected


def test_a_known_field_without_a_value_stays_empty(loader):
    loader._env_data = {"FORM_NAME": "Jan", "FORM_MESSAGE": "Hello"}
    loader._field_values = {}
    loader._build_field_values()
    assert loader.get_value_for_field(field_name="company", field_id="c", field_label="Company name") is None
    assert loader.get_value_for_field(field_label="Nazwa firmy") is None
    assert loader.get_value_for_field(field_name="x", field_type="email") is None


def test_json_data_is_used_for_every_name_of_the_same_field(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "form_data.json").write_text(json.dumps({"fields": {"company": "Acme", "nip": "123"}}))
    loader = FormDataLoader()
    assert loader.get_value_for_field(field_label="Nazwa firmy") == "Acme"
    assert loader.get_value_for_field(field_name="nip") == "123"
