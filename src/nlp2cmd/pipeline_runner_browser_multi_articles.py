"""Article extraction step of legacy multi-action browser runs."""

from __future__ import annotations

from typing import Any, Literal
from urllib.parse import urldefrag, urljoin

from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.pipeline_runner_utils import RunnerResult

ActionOutcome = RunnerResult | Literal["continue"] | None

_LINKS_PER_SELECTOR = 20
_LISTED_ARTICLES = 10
_MIN_CONTENT = 100
_SHOWN_CONTENT = 2000


def _failure(action_index: int, message: str) -> RunnerResult:
    return RunnerResult(success=False, kind="dom", error=f"Action {action_index}: {message}")


def _say(state: MultiActionState, text: str) -> None:
    state.console_wrapper.print(text, language="text")


def _article_links(state: MultiActionState) -> list[dict[str, str]]:
    """Titled web links of the page, each address once, article links first."""
    here = urldefrag(state.page.url)[0]
    links: dict[str, str] = {}
    for selector in state.schema_loader.get_article_link_selectors():
        try:
            found = state.page.locator(selector).all()
        except Exception:
            continue
        for link in found[:_LINKS_PER_SELECTOR]:
            try:
                href = (link.get_attribute("href") or "").strip()
                title = " ".join(link.inner_text().split())
            except Exception:
                continue
            url = urldefrag(urljoin(here, href))[0]
            if title and url.startswith(("http://", "https://")) and url != here:
                links.setdefault(url, title)
    return [{"title": title, "url": url} for url, title in links.items()]


def _on_topic(links: list[dict[str, str]], topic: str) -> list[dict[str, str]]:
    """Links whose title has the whole topic, or else one of its words."""
    wanted = topic.lower()
    whole = [link for link in links if wanted in link["title"].lower()]
    words = [word for word in wanted.split() if len(word) > 2]
    return whole or [link for link in links if any(word in link["title"].lower() for word in words)]


def _article_text(state: MultiActionState) -> str:
    for selector in [*state.schema_loader.get_article_content_selectors(), "main"]:
        try:
            element = state.page.locator(selector).first
            if element.count() == 0:
                continue
            lines = [line.strip() for line in element.inner_text().split("\n")]
        except Exception:
            continue
        text = "\n".join(line for line in lines if line)
        if len(text) > _MIN_CONTENT:
            return text
    return ""


class BrowserMultiArticleMixin:
    """List the articles of a page, or read the first one."""

    def _legacy_multi_extract_article(
        self, state: MultiActionState, action_spec: dict[str, Any], action_index: int
    ) -> ActionOutcome:
        try:
            state.page.wait_for_load_state("domcontentloaded", timeout=5000)
            state.page.wait_for_timeout(1000)
            links = _article_links(state)
            if not links:
                return _failure(action_index, "No article links found")
            topic = str(action_spec.get("topic") or "").strip()
            if topic:
                links = _on_topic(links, topic)
                if not links:
                    return _failure(action_index, f"No article found about: {topic}")
            if action_spec.get("mode") == "list":
                _say(state, f"Found {len(links)} articles:")
                for link in links[:_LISTED_ARTICLES]:
                    _say(state, f"- {link['title']}\n  {link['url']}")
                if len(links) > _LISTED_ARTICLES:
                    _say(state, f"... and {len(links) - _LISTED_ARTICLES} more")
                state.extracted_data.extend(links)
                return None
            return self._read_article(state, links[0], action_index)
        except Exception as e:
            return _failure(action_index, f"Article extraction failed: {e}")

    def _read_article(
        self, state: MultiActionState, link: dict[str, str], action_index: int
    ) -> ActionOutcome:
        _say(state, f"Title: {link['title']}\nURL: {link['url']}")
        state.page.goto(link["url"], wait_until="domcontentloaded")
        state.page.wait_for_timeout(1500)
        text = _article_text(state)
        if not text:
            return _failure(action_index, "Could not extract article content")
        _say(state, text[:_SHOWN_CONTENT])
        if len(text) > _SHOWN_CONTENT:
            _say(state, f"... (truncated, {len(text)} characters in total)")
        # Without an "url" key, saving this record writes the text and not only the address.
        state.extracted_data.append({"title": link["title"], "content": text, "source": link["url"]})
        return None
