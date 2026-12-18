"""A saved password is typed only on the website it belongs to (PLF-159)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import nlp2cmd.automation.password_store as password_store_module
from nlp2cmd.automation.credential import Credential
from nlp2cmd.step_handlers.session import CheckSessionHandler


def _credential(host):
    return Credential(url="", hostname=host, username="user", password="placeholder", source="firefox")


@pytest.mark.parametrize(
    ("saved", "page_url", "typed"),
    [
        ("github.com", "https://github.com/login", True),
        ("github", "https://github.com/login", True),  # from GITHUB_PASSWORD
        ("openai", "https://auth.openai.com/log-in", True),
        ("github.com", "https://github.example.net/login", False),
        ("github", "https://github.example.net/login", False),
        ("github.com", "https://evil-github.com/login", False),
        ("github.com", "about:blank", False),
    ],
)
def test_password_is_typed_only_on_its_own_website(monkeypatch, saved, page_url, typed):
    store = SimpleNamespace(get_credentials=lambda service: _credential(saved))
    monkeypatch.setattr(password_store_module, "get_password_store", lambda: store)
    written = []
    field = SimpleNamespace(is_visible=lambda **options: True, fill=written.append, click=lambda **options: None)
    page = SimpleNamespace(
        url=page_url,
        query_selector=lambda selector: field,
        locator=lambda selector: SimpleNamespace(first=field),
        wait_for_timeout=lambda ms: None,
        text_content=lambda selector: "login",
    )
    context = SimpleNamespace(page=page, console=SimpleNamespace(print=lambda *args, **options: None), params={})
    handler = CheckSessionHandler()
    monkeypatch.setattr(handler, "_debug", lambda *args: None)
    assert handler._handle_login_page(context, "github", "").value == "needs_login"
    assert written == (["user", "placeholder"] if typed else [])
