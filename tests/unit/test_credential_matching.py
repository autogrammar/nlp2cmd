"""Saved passwords are used only on their own website (PLF-159)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

import nlp2cmd.automation.bitwarden_reader as bitwarden_module
from nlp2cmd.automation.bitwarden_reader import BitwardenReader
from nlp2cmd.automation.credential import Credential
from nlp2cmd.automation.env_password_reader import EnvPasswordReader
from nlp2cmd.automation.kee_pass_xc_reader import KeePassXCReader


def _credential(host, url=""):
    return Credential(url=url, hostname=host, username="user", password="placeholder", source="firefox")


@pytest.mark.parametrize(
    ("saved", "website"),
    [
        ("github.com", "github.com"),
        ("github.com", "https://GitHub.com/login?next=/"),
        ("github.com", "gist.github.com"),
        ("login.github.com", "github.com"),
        ("https://github.com/login", "github.com"),
        ("platform.openai.com", "openai"),
        ("shop.example.co.uk", "example"),
        ("github", "github.com"),
        ("localhost", "http://localhost:8080/login"),
    ],
)
def test_own_website_matches(saved, website):
    assert _credential(saved).matches_domain(website)


@pytest.mark.parametrize(
    ("saved", "website"),
    [
        ("github.com", "evil-github.com"),
        ("github.com", "github.com.example.net"),
        ("github.com", "https://example.net/?u=github.com"),
        ("github.com", "https://github.com@example.net/"),
        ("x.com", "fedex.com"),
        ("fedex.com", "x.com"),
        ("github.com", "com"),
        ("github.example.net", "github"),
        ("github", "github.example.net"),
        ("", "example.com"),
        ("example.com", ""),
        ("example.com", "http://[broken"),
    ],
)
def test_other_website_does_not_match(saved, website):
    assert not _credential(saved).matches_domain(website)


def test_environment_password_is_only_for_its_service(monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **options: False, raising=False)
    monkeypatch.setenv("GITHUB_EMAIL", "user")
    monkeypatch.setenv("GITHUB_PASSWORD", "placeholder")
    reader = EnvPasswordReader()
    for own in ("github", "github.com", "https://gist.github.com/login"):
        assert reader.get_credentials(own).password == "placeholder"
    for other in ("evil-github.com", "github.example.net", "https://example.net/github", ""):
        assert reader.get_credentials(other) is None


def test_bitwarden_returns_only_entries_of_the_website(monkeypatch):
    def item(*uris):
        return {"login": {"username": "user", "password": "placeholder", "uris": [{"uri": uri} for uri in uris]}}

    items = [
        item("https://evil-github.com"),
        item(),
        item(None),
        {"login": {"username": "user", "password": "placeholder", "uris": None}},
        item("https://example.net", "https://github.com/login"),
    ]
    reader = BitwardenReader()
    monkeypatch.setattr(reader, "available", lambda: True)
    reader._session = "session"
    result = SimpleNamespace(returncode=0, stdout=json.dumps(items), stderr="")
    monkeypatch.setattr(bitwarden_module.subprocess, "run", lambda *args, **options: result)
    assert [cred.url for cred in reader.search("github.com")] == ["https://github.com/login"]


def test_keepassxc_returns_only_entries_of_the_website(monkeypatch):
    entries = {"a": _credential("evil-github.com"), "b": _credential(""), "c": _credential("github.com"), "d": None}
    reader = KeePassXCReader(db_path="demo.kdbx")
    monkeypatch.setattr(reader, "available", lambda: True)
    monkeypatch.setattr(reader, "_read_entry", lambda path, password: entries[path])
    result = SimpleNamespace(returncode=0, stdout="\n".join(entries), stderr="")
    monkeypatch.setattr("subprocess.run", lambda *args, **options: result)
    assert [cred.hostname for cred in reader.search("github.com")] == ["github.com"]
