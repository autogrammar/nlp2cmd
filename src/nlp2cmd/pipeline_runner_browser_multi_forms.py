"""Steps of a browser plan that find, fill and send a form."""

from __future__ import annotations

import sys
from typing import Any, Literal
from urllib.parse import urljoin

from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.pipeline_runner_utils import (
    _filter_form_fields,
    RunnerResult,
    get_timestamp,
    ask_for_screenshot,
    take_screenshot,
)
from nlp2cmd.utils.yaml_compat import yaml

ActionOutcome = RunnerResult | Literal["continue"] | None

_CONTACT_PATHS = (
    "/kontakt",
    "/kontakt/",
    "/kontakt.html",
    "/kontakt.php",
    "/kontakt-i-dane",
    "/kontakt-2",
    "/kontakt-2/",
    "/contact",
    "/contact/",
)
_CONTACT_LINKS = (
    'a[href*="kontakt" i]',
    'a:has-text("Kontakt")',
    'a:has-text("Kontakt") >> visible=true',
    'a:has-text("Contact")',
    'a[href*="contact" i]',
)
_CONTACT_INFO_SCRIPT = r"""() => {
    const mailto = Array.from(document.querySelectorAll('a[href^="mailto:"]'))
        .map(a => (a.getAttribute('href') || '').trim())
        .filter(Boolean);
    const tel = Array.from(document.querySelectorAll('a[href^="tel:"]'))
        .map(a => (a.getAttribute('href') || '').trim())
        .filter(Boolean);

    const text = (document.body && (document.body.innerText || document.body.textContent)) ? (document.body.innerText || document.body.textContent) : '';

    const emails = [];
    const emailRe = /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi;
    let m;
    while ((m = emailRe.exec(text)) !== null) {
        emails.push(m[0]);
        if (emails.length >= 20) break;
    }

    const phones = [];
    const phoneRe = /\b(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{2,4}[\s.-]?\d{2,4}[\s.-]?\d{2,4}\b/g;
    let p;
    while ((p = phoneRe.exec(text)) !== null) {
        const cand = (p[0] || '').trim();
        if (!cand) continue;
        // Keep only plausible lengths
        const digits = cand.replace(/\D/g, '');
        if (digits.length < 7 || digits.length > 15) continue;
        phones.push(cand);
        if (phones.length >= 20) break;
    }

    const uniq = (arr) => Array.from(new Set(arr));
    return {
        mailto: uniq(mailto),
        tel: uniq(tel),
        emails: uniq(emails),
        phones: uniq(phones),
    };
}"""


def _value_or(default: Any, read: Any) -> Any:
    """The value for a report, or the default if the page cannot give it."""
    try:
        return read()
    except Exception:
        return default


def _failure(state: MultiActionState, error: str) -> RunnerResult:
    detected = len(state.detected_form_fields or [])
    return RunnerResult(
        success=False, kind="dom", error=error, data={"url": state.url, "form_fields_detected": detected}
    )


class BrowserMultiFormMixin:
    """Form discovery/fill legacy actions."""

    def _legacy_multi_fill_form(
        self,
        state: MultiActionState,
        action_spec: dict[str, Any],
        action_index: int,
    ) -> ActionOutcome:
        """Find a form on the page or the site and fill it from .env and data/*.json."""
        try:
            from nlp2cmd.web_schema.form_handler import FormHandler

            handler = FormHandler(console=state.console, use_markdown=True)
            state.saw_fill_form_action = True
            self._wait_for_form_page(state)

            self._say(state, "🔍 Detecting form fields...")
            fields = self._detect_fields(state, handler)
            if not fields:
                self._say(state, "No form fields detected on this page")
                fields = (
                    self._explore_for_fields(state, handler)
                    or self._fields_on_contact_paths(state, handler)
                    or self._fields_behind_contact_link(state, handler)
                    or self._fields_in_frames(state, handler)
                )
            if not fields:
                return self._contact_info_instead(state)

            if problem := self._fill_fields(state, handler, fields):
                return _failure(state, f"Action {action_index}: {problem}")
            self._offer_screenshot(state)
        except Exception as e:
            self._say(state, f"fill_form failed: {e}")
            return _failure(state, f"fill_form error: {e}")
        return None

    @staticmethod
    def _say(state: MultiActionState, message: str) -> None:
        state.console_wrapper.print(message, language="text")

    @staticmethod
    def _report(state: MultiActionState, **values: Any) -> None:
        try:
            text = yaml.safe_dump(values, sort_keys=False, allow_unicode=True).rstrip()
            state.console_wrapper.print(text, language="yaml")
        except Exception:
            pass

    def _wait_for_form_page(self, state: MultiActionState) -> None:
        # Analytics, chat widgets and websockets can prevent "networkidle".
        self._say(state, "⏳ Waiting for page to load...")
        for event, timeout in (("networkidle", 5000), ("domcontentloaded", 10000)):
            try:
                state.page.wait_for_load_state(event, timeout=timeout)
                break
            except Exception:
                continue
        state.page.wait_for_timeout(1500)

    # Where is the form?

    @staticmethod
    def _detect_fields(state: MultiActionState, handler: Any, target: Any = None) -> list:
        """Fields without cookie, search, captcha and comment fields, in a page or a frame."""
        target = target or state.page
        fields = _filter_form_fields(handler.detect_form_fields(target), state.console_wrapper)
        state.form_target = target
        state.detected_form_fields = fields
        return fields

    def _explore_for_fields(self, state: MultiActionState, handler: Any) -> list:
        from nlp2cmd.web_schema.site_explorer import SiteExplorer

        limits = {"max_depth": 2, "max_pages": 8}
        self._report(state, status="form_discovery_started", strategy="site_explorer", **limits, url=state.url)
        try:
            found = SiteExplorer(**limits, headless=self.headless).find_form(
                url=state.url, intent="contact", page=state.page, context=state.context, close_browser=False
            )
            if not (found.success and found.form_url):
                return []
            self._say(state, f"✓ Found form at: {found.form_url}")
            if found.form_url != state.page.url:
                state.page.goto(found.form_url, wait_until="domcontentloaded")
                state.page.wait_for_timeout(1500)
            return self._detect_fields(state, handler)
        except Exception as e:
            self._say(state, f"Site exploration failed: {e}")
            return []

    def _fields_on_contact_paths(self, state: MultiActionState, handler: Any) -> list:
        """Try the usual addresses: many sites hide the link in a menu."""
        base = str(state.page.url or state.url)
        attempts: list[dict[str, Any]] = []
        fields: list = []
        for path in _CONTACT_PATHS:
            attempt: dict[str, Any] = {"candidate": urljoin(base, path)}
            attempts.append(attempt)
            try:
                fields = self._visit_contact_path(state, handler, attempt)
            except Exception:
                attempt["error"] = "goto_failed"
            if fields:
                break
        self._report(state, status="direct_contact_nav_attempts", base=base, attempts=attempts)
        return fields

    def _visit_contact_path(self, state: MultiActionState, handler: Any, attempt: dict[str, Any]) -> list:
        page = state.page
        response = page.goto(attempt["candidate"], wait_until="domcontentloaded", timeout=12000)
        page.wait_for_timeout(1200)
        self._dismiss_popups(page, state.schema_loader)
        # Some sites add the form only after a scroll.
        _value_or(None, lambda: page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)"))
        page.wait_for_timeout(900)
        attempt["forms"] = _value_or(
            None, lambda: int(page.evaluate("() => document.querySelectorAll('form').length"))
        )
        attempt["status"] = _value_or(None, lambda: int(response.status))
        attempt["final_url"] = str(page.url or "")
        attempt["title"] = _value_or("", page.title)
        return self._detect_fields(state, handler)

    def _fields_behind_contact_link(self, state: MultiActionState, handler: Any) -> list:
        for selector in _CONTACT_LINKS:
            try:
                link = state.page.locator(selector).first
                if link.count() == 0:
                    continue
                link.click(timeout=1500)
                state.page.wait_for_load_state("domcontentloaded", timeout=8000)
                state.page.wait_for_timeout(1200)
                self._say(state, "🔁 Retrying form field detection after navigating...")
                return self._detect_fields(state, handler)
            except Exception:
                continue
        return []

    def _fields_in_frames(self, state: MultiActionState, handler: Any) -> list:
        frames = list(getattr(state.page, "frames", []) or [])
        attempts: list[dict[str, Any]] = []
        fields: list = []
        for frame in frames[1:]:
            attempt: dict[str, Any] = {"frame_url": str(_value_or("", lambda: frame.url) or "")}
            attempts.append(attempt)
            try:
                fields = self._detect_fields(state, handler, frame)
                attempt["found_fields"] = len(fields)
            except Exception as e:
                attempt["error"] = str(e)
            if fields:
                break
        selected = "frame" if fields else "page"
        self._report(state, status="iframe_form_scan", frames=len(frames), attempts=attempts, selected=selected)
        return fields

    def _contact_info_instead(self, state: MultiActionState) -> RunnerResult:
        """Some contact pages have no form. Return the addresses and phone numbers."""
        empty: dict[str, Any] = {"mailto": [], "tel": [], "emails": [], "phones": []}
        contact_info = _value_or(empty, lambda: state.page.evaluate(_CONTACT_INFO_SCRIPT))
        url = str(state.page.url or state.url)
        self._report(
            state, status="no_contact_form_fallback_contact_info", url=url, contact_info=contact_info
        )
        return RunnerResult(
            success=True,
            kind="dom",
            data={
                "url": url,
                "contact_info": contact_info,
                "note": "No contact form detected; extracted contact info instead.",
            },
        )

    # Fill and send

    def _fill_fields(self, state: MultiActionState, handler: Any, fields: list) -> str | None:
        """Fill the form. Return the problem, or None if it is filled."""
        loader = state.schema_loader
        if loader.has_data():
            self._say(state, "📂 Loading form data from .env and data/...")
            data = handler.automatic_fill(fields, loader)
        elif _value_or(False, lambda: sys.stdin.isatty()):
            self._say(state, "No form data in .env or data/ - using interactive mode")
            data = handler.interactive_fill(fields)
        else:
            return "There are no values for the form. Add them to .env or data/."
        present = [selector for selector in data.fields if state.form_target.query_selector(selector)]
        if not present:
            return "No form field was filled, because no value matches the fields of the form."

        self._say(state, "📝 Filling form...")
        if not handler.fill_form(state.form_target, data):
            return "The form was not filled completely."
        state.filled_any_form_field = True
        state.filled_selector = present[0]
        state.page.wait_for_timeout(500)
        return None

    @staticmethod
    def _offer_screenshot(state: MultiActionState) -> None:
        if state.confirm:
            return
        try:
            path = f"./screenshots/form_{get_timestamp()}.png"
            wanted, path = ask_for_screenshot(state.console, path)
            if wanted:
                take_screenshot(state.page, path, state.console)
        except Exception:
            pass  # the screenshot is optional

    def _legacy_multi_submit(self, state: MultiActionState, action_index: int) -> ActionOutcome:
        """Click the submit button of the filled form, or of the page if nothing was filled."""
        if state.saw_fill_form_action and not state.filled_any_form_field:
            return _failure(state, f"Action {action_index}: The form is not sent, because no field was filled.")
        places = [state.page]
        if state.filled_selector:
            form = state.form_target.locator(state.filled_selector).first.locator("xpath=ancestor::form[1]")
            # A field outside a form element has its button somewhere else on the page.
            places = [form if form.count() else state.form_target]
        for place in places:
            for selector in state.schema_loader.get_submit_selectors():
                button = place.locator(selector).locator("visible=true").first
                try:
                    if button.count() == 0:
                        continue
                    button.click(timeout=3000)
                except Exception:
                    continue
                self._say(state, f"Form submitted via: {selector}")
                state.page.wait_for_timeout(2000)
                return None
        return _failure(state, f"Action {action_index}: Could not find a visible submit button.")

    def _legacy_multi_type(
        self, state: MultiActionState, action_spec: dict[str, Any], action_index: int
    ) -> ActionOutcome:
        text = str(action_spec.get("text") or "")
        if not text:
            return _failure(state, f"Action {action_index}: Missing text for type")
        selector = str(action_spec.get("selector") or "").strip()
        if selector and selector != "__auto__":
            selectors = [selector]  # never type into another field instead
        else:
            loader = state.schema_loader
            selectors = [*loader.get_type_selectors("search"), *loader.get_type_selectors("generic")]
        for candidate in dict.fromkeys(selectors):
            try:
                field = state.page.locator(candidate).locator("visible=true").first
                field.wait_for(state="visible", timeout=2000)
                field.fill("")
                field.press_sequentially(text, delay=50)
                state.page.wait_for_timeout(500)
                return None
            except Exception:
                continue
        return _failure(state, f"Action {action_index}: Could not find a field for the text: {selectors[0]}")

    def _legacy_multi_click(
        self, state: MultiActionState, action_spec: dict[str, Any], action_index: int
    ) -> ActionOutcome:
        selector = str(action_spec.get("selector") or "").strip()
        if not selector:
            return _failure(state, f"Action {action_index}: Missing selector for click")
        try:
            state.page.locator(selector).locator("visible=true").first.click(timeout=3000)
            state.page.wait_for_timeout(500)
        except Exception as e:
            return _failure(state, f"Action {action_index}: Could not click {selector}: {e}")
        return None

    def _legacy_multi_press(
        self, state: MultiActionState, action_spec: dict[str, Any], action_index: int
    ) -> ActionOutcome:
        key = str(action_spec.get("key") or "")
        if not key:
            return _failure(state, f"Action {action_index}: Missing key for press")
        state.page.keyboard.press(key)
        state.page.wait_for_timeout(500)
        return None
