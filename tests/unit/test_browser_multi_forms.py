"""Steps of a browser plan that find, fill and send a form (PLF-174, PLF-175, PLF-176)."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import nlp2cmd.pipeline_runner_browser_multi_forms as forms
import nlp2cmd.web_schema.form_handler as form_handler
import nlp2cmd.web_schema.site_explorer as site_explorer
from nlp2cmd.pipeline_runner import PipelineRunner
from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.utils.form_field_filters import _filter_form_fields

URL = "https://example.com/start"


def field(name, field_type="text"):
    return form_handler.FormField(selector=f"#{name}", field_type=field_type, name=name, id=name)


FIELDS = [field("name"), field("email", "email")]


class Locator:
    """A locator that records the actions. `present` says which selectors exist."""

    def __init__(self, page, selector, parent=""):
        self.page, self.path = page, f"{parent}{selector}"

    @property
    def first(self):
        return self

    def locator(self, selector):
        if selector == "visible=true":
            return self
        return Locator(self.page, " > form" if "ancestor::form" in selector else selector, f"{self.path} ")

    def count(self):
        return int(self.path in self.page.present)

    def _do(self, action):
        if not self.count():
            raise TimeoutError(self.path)
        self.page.done.append((action, self.path))

    def click(self, timeout=None):
        self._do("click")
        self.page.url = self.page.links.get(self.path, self.page.url)

    def wait_for(self, state, timeout):
        self._do("wait")

    def fill(self, text):
        self._do("fill")

    def press_sequentially(self, text, delay):
        self._do(text)


class Page:
    """A browser page or frame. `forms` maps an address to its fields."""

    def __init__(self, forms=None, present=(), links=None, frames=()):
        self.url, self.forms, self.present = URL, forms or {}, set(present)
        self.links, self.frames, self.done, self.visited = links or {}, [self, *frames], [], []
        self.keyboard = SimpleNamespace(press=lambda key: self.done.append(("press", key)))

    def goto(self, url, **_):
        self.visited.append(url)
        self.url = url
        return SimpleNamespace(status=200)

    def locator(self, selector):
        return Locator(self, selector)

    def query_selector(self, selector):
        return selector in self.present or None

    def wait_for_load_state(self, *_, **__):
        pass

    def wait_for_timeout(self, _):
        pass

    def evaluate(self, script):
        return {"emails": ["a@example.com"]} if "mailto" in script else 1

    def title(self):
        return "Title"


@pytest.fixture
def run(monkeypatch):
    """Run steps on a page; the form handler and the site explorer are replaced."""
    options = SimpleNamespace(values={"#name": "Jan"}, filled=[], ok=True, found=None, has_data=True)

    class Handler:
        def __init__(self, **_):
            pass

        def detect_form_fields(self, target):
            return list(target.forms.get(target.url, []))

        def automatic_fill(self, fields, loader):
            return form_handler.FormData(fields=dict(options.values))

        interactive_fill = None

        def fill_form(self, target, data):
            options.filled.append((target, data.fields))
            return options.ok

    def find_form(**_):
        return SimpleNamespace(success=bool(options.found), form_url=options.found)

    monkeypatch.setattr(form_handler, "FormHandler", Handler)
    monkeypatch.setattr(site_explorer, "SiteExplorer", lambda **_: SimpleNamespace(find_form=find_form))
    monkeypatch.setattr(forms.sys, "stdin", SimpleNamespace(isatty=lambda: False))
    runner = PipelineRunner(headless=True)
    monkeypatch.setattr(runner, "_dismiss_popups", lambda *_: None, raising=False)

    def start(page, *steps, confirm=True):
        loader = SimpleNamespace(
            has_data=lambda: options.has_data,
            get_submit_selectors=lambda: ["[type=submit]", "#send"],
            get_type_selectors=lambda kind: [f"#{kind}", "#any"],
        )
        state = MultiActionState(
            page=page, context=None, url=URL, schema_loader=loader, console=MagicMock(),
            console_wrapper=MagicMock(), confirm=confirm,
        )
        options.state = state
        for index, step in enumerate(steps):
            step = {"action": step} if isinstance(step, str) else step
            result = runner._dispatch_legacy_multi_action(state, step["action"], step, index)
            if result is not None:
                return result
        return None

    options.start = start
    return options


# Fill


def test_the_form_is_filled(run):
    page = Page({URL: FIELDS}, present=["#name"])
    assert run.start(page, "fill_form") is None
    assert run.filled == [(page, {"#name": "Jan"})]


@pytest.mark.parametrize(
    ("changes", "present", "error"),
    [
        ({"values": {}}, ["#name"], "No form field was filled"),
        ({}, [], "No form field was filled"),
        ({"ok": False}, ["#name"], "not filled completely"),
        ({"has_data": False}, ["#name"], "no values for the form"),
    ],
)
def test_a_form_that_is_not_filled_is_a_failure_and_is_not_sent(run, changes, present, error):
    vars(run).update(changes)
    page = Page({URL: FIELDS}, present=[*present, "[type=submit]", "#name  > form [type=submit]"])
    result = run.start(page, "fill_form", "submit")
    assert not result.success and error in result.error
    assert page.done == []


# Find


def test_the_explorer_finds_the_form(run):
    run.found = "https://example.com/form"
    page = Page({run.found: FIELDS}, present=["#name"])
    assert run.start(page, "fill_form") is None
    assert page.visited == [run.found]


def test_the_usual_addresses_are_tried(run):
    page = Page({"https://example.com/kontakt.html": FIELDS}, present=["#name"])
    assert run.start(page, "fill_form") is None
    assert page.visited[-1] == "https://example.com/kontakt.html"


def test_the_contact_link_is_followed(run):
    link = 'a:has-text("Contact")'
    page = Page({"https://example.com/c": FIELDS}, present=["#name", link], links={link: "https://example.com/c"})
    assert run.start(page, "fill_form") is None
    assert ("click", link) in page.done


def test_a_form_in_a_frame_is_filled_and_sent_there(run):
    frame = Page({URL: FIELDS}, present=["#name", "#name  > form", "#name  > form [type=submit]"])
    page = Page(present=["[type=submit]"], frames=[frame])
    assert run.start(page, "fill_form", "submit") is None
    assert run.filled[0][0] is frame
    assert (page.done, frame.done) == ([], [("click", "#name  > form [type=submit]")])


def test_the_contact_details_are_returned_without_a_form(run):
    result = run.start(Page(), "fill_form", "submit")
    assert result.success and result.data["contact_info"] == {"emails": ["a@example.com"]}
    assert run.filled == []


# Send, type, click, press


def test_the_button_of_the_filled_form_is_used(run):
    page = Page({URL: FIELDS}, present=["#name", "[type=submit]", "#name  > form", "#name  > form #send"])
    assert run.start(page, "fill_form", "submit") is None
    assert page.done == [("click", "#name  > form #send")]


def test_a_form_without_its_own_button_does_not_use_another_one(run):
    page = Page({URL: FIELDS}, present=["#name", "[type=submit]", "#name  > form"])
    result = run.start(page, "fill_form", "submit")
    assert "Could not find a visible submit button" in result.error
    assert page.done == []


def test_fields_outside_a_form_use_the_button_of_the_page(run):
    page = Page({URL: FIELDS}, present=["#name", "[type=submit]"])
    assert run.start(page, "fill_form", "submit") is None
    assert page.done == [("click", "[type=submit]")]


def test_submit_without_filling_uses_the_page(run):
    page = Page(present=["#send"])
    assert run.start(page, "submit") is None
    assert page.done == [("click", "#send")]


def test_text_is_typed_into_the_given_field_only(run):
    step = {"action": "type", "selector": "#login", "text": "abc"}
    page = Page(present=["#login", "#any"])
    assert run.start(page, step) is None
    assert page.done[-1] == ("abc", "#login")
    page = Page(present=["#any"])
    assert "Could not find a field" in run.start(page, step).error
    assert page.done == []


def test_a_field_is_chosen_for_text_without_a_selector(run):
    page = Page(present=["#any"])
    assert run.start(page, {"action": "type", "selector": "__auto__", "text": "abc"}) is None
    assert page.done[-1] == ("abc", "#any")


def test_click_and_press(run):
    page = Page(present=["#ok"])
    assert run.start(page, {"action": "click", "selector": "#ok"}, {"action": "press", "key": "Enter"}) is None
    assert page.done == [("click", "#ok"), ("press", "Enter")]
    assert "Could not click #no" in run.start(page, {"action": "click", "selector": "#no"}).error


@pytest.mark.parametrize("action", ["type", "click", "press"])
def test_a_step_without_its_value_is_an_error(run, action):
    assert "Missing" in run.start(Page(), action).error


@pytest.mark.parametrize("action", ["submit", "click"])
def test_sending_and_clicking_need_a_confirmation(action):
    payload = {"url": URL, "actions": [{"action": action, "selector": "#ok"}]}
    result = PipelineRunner(headless=True)._run_dom_multi_action(
        payload, dry_run=False, confirm=False, web_url=None
    )
    assert not result.success
    assert (result.data["requires_confirmation"], result.data["confirmation_reason"]) == (True, action)


# Comment forms


def test_a_contact_form_with_a_field_named_email_is_used():
    fields = [*FIELDS, field("message", "textarea")]
    assert _filter_form_fields(fields) == fields


@pytest.mark.parametrize("name", ["comment", "author", "comment_post_id"])
def test_a_comment_form_is_ignored(name):
    assert _filter_form_fields([*FIELDS, field(name)]) == []
