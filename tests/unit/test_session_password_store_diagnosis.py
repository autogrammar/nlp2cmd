"""Characterization tests for SessionPasswordStore.print_diagnosis (PLF-131).

The rendered console text is pinned so that splitting the method into helpers
keeps the output byte-for-byte identical.
"""

from __future__ import annotations

import io

import pytest
import rich.console

from nlp2cmd.automation.session_password_store import SessionPasswordStore

_RealConsole = rich.console.Console


def _row(service, *, api=False, login=False, user_only=False, user=None, source=None, env_var=None):
    return {
        "service": service,
        "env_var": env_var or f"{service.upper()}_API_KEY",
        "has_api_key": api,
        "has_login": login,
        "has_user_only": user_only,
        "login_user": user,
        "login_source": source,
    }


ROWS = [
    _row("openrouter", api=True, login=True, user="someone.with.a.very.long.name@example.org", source="firefox"),
    _row("groq", api=True),
    _row("mistral", login=True, user="m-user", source="keepassxc"),
    _row("deepseek", user_only=True, user="half-user", source="env"),
    _row("cohere"),
    _row("together"),
]


def _render(monkeypatch, store, *, backends, rows, cached=0, verbose=False):
    buffer = io.StringIO()

    def console_factory(*args, **kwargs):
        return _RealConsole(file=buffer, width=120, color_system=None, force_terminal=False)

    monkeypatch.setattr(rich.console, "Console", console_factory)
    monkeypatch.setattr(store, "_ensure_loaded", lambda: None)
    monkeypatch.setattr(store, "list_backends", lambda: backends)
    monkeypatch.setattr(store, "diagnose_providers", lambda: rows)
    store._cache = {f"k{i}": object() for i in range(cached)}
    store.print_diagnosis(verbose=verbose)
    return buffer.getvalue()


@pytest.fixture
def store():
    return SessionPasswordStore(backend="auto")


def test_backend_lines_and_hints(monkeypatch, store):
    out = _render(
        monkeypatch,
        store,
        backends={"env": True, "firefox": True, "keepassxc": False, "bitwarden": False},
        rows=[],
        cached=3,
    )
    lines = out.splitlines()
    assert lines[:6] == [
        "",
        "🔐 Password Store — Backends",
        "  ✓ env",
        "  ✓ firefox (3 haseł)",
        "  ✗ keepassxc (ustaw NLP2CMD_KEEPASSXC_DB)",
        "  ✗ bitwarden (ustaw BW_SESSION)",
    ]


def test_backend_hints_absent_when_state_does_not_need_them(monkeypatch, store):
    out = _render(
        monkeypatch,
        store,
        backends={"env": True, "firefox": False, "keepassxc": True, "bitwarden": True},
        rows=[],
    )
    assert out.splitlines()[2:6] == ["  ✓ env", "  ✗ firefox", "  ✓ keepassxc", "  ✓ bitwarden"]


def test_provider_table_cells(monkeypatch, store):
    out = _render(monkeypatch, store, backends={"env": True}, rows=ROWS)
    assert "API Provider Credentials" in out
    row_lines = {name: next(line for line in out.splitlines() if f" {name} " in line) for name in
                 ("openrouter", "groq", "mistral", "deepseek", "cohere", "together")}
    assert "🟢" in row_lines["openrouter"]
    assert "✓ $OPENROUTER_API_KEY" in row_lines["openrouter"]
    # login users are cut at 25 characters
    assert "✓ someone.with.a.very.long. " in row_lines["openrouter"]
    assert "someone.with.a.very.long.n" not in row_lines["openrouter"]
    assert "firefox" in row_lines["openrouter"]
    assert "🟡" in row_lines["groq"] and "✓ $GROQ_API_KEY" in row_lines["groq"]
    assert "🟡" in row_lines["mistral"] and "✓ m-user" in row_lines["mistral"]
    assert "🔴" in row_lines["deepseek"] and "½ half-user (no pass)" in row_lines["deepseek"]
    assert "🔴" in row_lines["cohere"] and row_lines["cohere"].count("—") == 3


def test_summary_and_suggestions(monkeypatch, store):
    out = _render(monkeypatch, store, backends={"env": True}, rows=ROWS)
    assert "  Podsumowanie: 1🟢 2🟡 3🔴 z 6 providerów" in out.splitlines()
    assert "  Brak danych: deepseek, cohere, together" in out.splitlines()
    assert "  Tip: Zaloguj się na te serwisy w Firefox, aby nlp2cmd mógł użyć auto-login." in out.splitlines()
    assert "Łącznie haseł w cache" not in out


def test_no_suggestions_when_every_provider_has_credentials(monkeypatch, store):
    out = _render(monkeypatch, store, backends={"env": True}, rows=ROWS[:3])
    assert "  Podsumowanie: 1🟢 2🟡 0🔴 z 3 providerów" in out.splitlines()
    assert "Brak danych" not in out
    assert "Tip:" not in out


def test_verbose_footer(monkeypatch, store):
    out = _render(monkeypatch, store, backends={"env": True}, rows=[], cached=2, verbose=True)
    lines = out.splitlines()
    assert lines[-2:] == [
        "  Łącznie haseł w cache: 2",
        "  Konfiguracja: NLP2CMD_PASSWORD_BACKEND=auto",
    ]

