"""Characterization tests for FormHandler.detect_form_fields (PLF-130, PLF-139).

A small fake of the Playwright page/element API pins the detected fields,
their order and the debug log, including the exception paths, so the method
can be split into helpers without changing its result.
"""

from __future__ import annotations

import io

from rich.console import Console

from nlp2cmd.web_schema.form_handler import FormField, FormHandler


class Boom(Exception):
    pass


class FakeElement:
    def __init__(self, tag="input", attrs=None, *, text="", css_path=None, children=None,
                 raise_attr=False, raise_eval=False, raise_children=False):
        self.tag = tag
        self.attrs = attrs or {}
        self.text = text
        self.css_path = css_path
        self.children = children or {}
        self.raise_attr = raise_attr
        self.raise_eval = raise_eval
        self.raise_children = raise_children

    def get_attribute(self, name):
        if self.raise_attr:
            raise Boom(name)
        return self.attrs.get(name)

    def evaluate(self, script):
        if self.raise_eval:
            raise Boom("evaluate")
        if script.strip() == "e => e.tagName.toLowerCase()":
            return self.tag
        return self.css_path

    def inner_text(self):
        return self.text

    def query_selector_all(self, selector):
        if self.raise_children:
            raise Boom(selector)
        return list(self.children.get(selector, []))


class FakePage:
    def __init__(self, selectors=None, labels=None, *, raise_forms=False, raise_labels=()):
        self.selectors = selectors or {}
        self.labels = labels or {}
        self.raise_forms = raise_forms
        self.raise_labels = set(raise_labels)

    def query_selector_all(self, selector):
        if selector == "form" and self.raise_forms:
            raise Boom("form")
        return list(self.selectors.get(selector, []))

    def query_selector(self, selector):
        for ident, text in self.labels.items():
            if selector == f'label[for="{ident}"]':
                if ident in self.raise_labels:
                    raise Boom(selector)
                return FakeElement("label", text=text) if text is not None else None
        return None


INPUTS = 'input:not([type="hidden"]):not([type="submit"]):not([type="button"])'
DIVS = 'div[role="textbox"], div[data-input], div[data-field]'


def _handler():
    buffer = io.StringIO()
    handler = FormHandler(console=Console(file=buffer, width=200, color_system=None))
    return handler, buffer


def _rich_page():
    form_email = FakeElement(attrs={"type": "email", "name": "email", "id": "em", "placeholder": "you@x", "required": ""})
    form_named = FakeElement(attrs={"name": "phone"})
    form_textarea = FakeElement("textarea", {"name": "msg", "placeholder": "Hi"})
    form_textarea_noname = FakeElement("textarea", {}, css_path="form > textarea:nth-of-type(2)")
    form = FakeElement("form", children={INPUTS: [form_email, form_named], "textarea": [form_textarea, form_textarea_noname]})

    search = FakeElement(attrs={"type": "search", "name": "q"})
    pathless = FakeElement(attrs={"type": "text"}, css_path=None)
    css_only = FakeElement(attrs={}, css_path="div.box > input")
    broken = FakeElement(raise_attr=True)
    named_textarea_eval_fails = FakeElement("textarea", {"name": "notes"}, raise_eval=True)
    hidden = FakeElement(attrs={"type": "hidden"})

    ce_id = FakeElement("div", {"id": "editor", "class": "ql-editor"})
    ce_class = FakeElement("div", {"class": "rich text"})
    ce_none = FakeElement("div", {})
    ce_label_fails = FakeElement("div", {"id": "bad"})

    div_id = FakeElement("div", {"id": "d1", "role": "textbox"})
    div_input = FakeElement("div", {"data-input": "city"})
    div_field = FakeElement("div", {"data-field": "zip"})
    div_none = FakeElement("div", {"role": "textbox"})

    opt = lambda t: FakeElement("option", text=t)  # noqa: E731
    sel_id = FakeElement("select", {"id": "country", "required": ""}, children={"option": [opt(" PL "), opt(""), opt("DE")]})
    sel_name = FakeElement("select", {"name": "size"}, children={"option": [opt("S")]})
    sel_none = FakeElement("select", {}, children={"option": []})
    sel_broken = FakeElement("select", {"name": "x"}, raise_children=True)

    page = FakePage(
        selectors={
            "form": [form],
            "input": [form_email, form_named, search, pathless, css_only, broken, hidden],
            INPUTS: [form_email, form_named, search, pathless, css_only, broken],
            "textarea": [form_textarea, named_textarea_eval_fails],
            '[contenteditable="true"]': [ce_id, ce_class, ce_none, ce_label_fails],
            DIVS: [div_id, div_input, div_field, div_none],
            "select": [sel_id, sel_name, sel_none, sel_broken],
        },
        labels={"em": " E-mail ", "editor": "Body", "country": "Country", "bad": "x", "d1": "ignored"},
        raise_labels={"bad"},
    )
    return page


EXPECTED_FIELDS = [
    FormField(selector="#em", field_type="email", name="email", id="em", label="E-mail", placeholder="you@x", required=True),
    FormField(selector='input[name="phone"]', field_type="text", name="phone"),
    FormField(selector='textarea[name="msg"]', field_type="textarea", name="msg", placeholder="Hi"),
    FormField(selector="form > textarea:nth-of-type(2)", field_type="textarea"),
    # the page-wide scan no longer repeats the <form> fields (PLF-139)
    FormField(selector='input[name="q"]', field_type="search", name="q"),
    FormField(selector="div.box > input", field_type="text"),
    # tag lookup failed, so the generic input selector is used
    FormField(selector='input[name="notes"]', field_type="textarea", name="notes"),
    FormField(selector="#editor", field_type="contenteditable", id="editor", label="Body"),
    FormField(selector=".rich.text", field_type="contenteditable"),
    FormField(selector="#d1", field_type="div-input", id="d1"),
    FormField(selector='[data-input="city"]', field_type="div-input", name="city"),
    FormField(selector='[data-field="zip"]', field_type="div-input", name="zip"),
    FormField(selector="#country", field_type="select", id="country", label="Country", required=True, options=["PL", "DE"]),
    FormField(selector='select[name="size"]', field_type="select", name="size", options=["S"]),
]

EXPECTED_LOG = """\
status: forms_total
count: 1
status: form_input_detected
type: email
name: email
id: em
placeholder: you@x
status: form_input_detected
type: text
name: phone
id: null
placeholder: null
status: form_textarea_detected
name: msg
id: null
placeholder: Hi
status: form_textarea_detected
name: null
id: null
placeholder: null
status: form_inputs_total
count: 7
status: form_inputs_visible
count: 6
status: form_input_detected
type: email
name: email
id: em
placeholder: you@x
status: form_input_detected
type: text
name: phone
id: null
placeholder: null
status: form_input_detected
type: search
name: q
id: null
placeholder: null
status: form_input_detected
type: text
name: null
id: null
placeholder: null
status: form_input_detected
type: text
name: null
id: null
placeholder: null
status: form_textareas
count: 2
status: form_textarea_detected
name: msg
id: null
placeholder: Hi
status: form_textarea_detected
name: notes
id: null
placeholder: null
status: form_contenteditable
count: 4
status: form_contenteditable_detected
id: editor
class: ql-editor
status: form_contenteditable_detected
id: null
class: rich text
status: form_contenteditable_detected
id: null
class: null
status: form_contenteditable_detected
id: bad
class: null
status: form_div_inputs
count: 4
status: form_div_input_detected
id: d1
role: textbox
data_input: null
data_field: null
status: form_div_input_detected
id: null
role: null
data_input: city
data_field: null
status: form_div_input_detected
id: null
role: null
data_input: null
data_field: zip
status: form_div_input_detected
id: null
role: textbox
data_input: null
data_field: null
"""


def test_detected_fields_and_order():
    handler, _ = _handler()
    assert handler.detect_form_fields(_rich_page()) == EXPECTED_FIELDS


def test_debug_log():
    handler, buffer = _handler()
    handler.detect_form_fields(_rich_page())
    assert buffer.getvalue() == EXPECTED_LOG


def test_form_query_failure_falls_back_to_page_scan():
    handler, buffer = _handler()
    inp = FakeElement(attrs={"name": "a"})
    page = FakePage({"input": [inp], INPUTS: [inp]}, raise_forms=True)
    assert handler.detect_form_fields(page) == [FormField(selector='input[name="a"]', field_type="text", name="a")]
    assert "forms_total" not in buffer.getvalue()


def test_form_children_query_failure_skips_that_form():
    handler, _ = _handler()
    bad_form = FakeElement("form", raise_children=True)
    page = FakePage({"form": [bad_form]})
    assert handler.detect_form_fields(page) == []


def test_label_lookup_failure_keeps_input_without_label():
    handler, _ = _handler()
    inp = FakeElement(attrs={"id": "i1"})
    page = FakePage({INPUTS: [inp]}, labels={"i1": "L"}, raise_labels={"i1"})
    assert handler.detect_form_fields(page) == [FormField(selector="#i1", field_type="text", id="i1")]


def test_only_first_ten_forms_are_scanned():
    handler, _ = _handler()
    forms = [FakeElement("form", children={INPUTS: [FakeElement(attrs={"name": f"f{i}"})]}) for i in range(12)]
    fields = handler.detect_form_fields(FakePage({"form": forms}))
    assert [f.name for f in fields] == [f"f{i}" for i in range(10)]


def test_empty_page():
    handler, buffer = _handler()
    assert handler.detect_form_fields(FakePage()) == []
    assert buffer.getvalue() == (
        "status: form_inputs_total\ncount: 0\n"
        "status: form_inputs_visible\ncount: 0\n"
        "status: form_textareas\ncount: 0\n"
        "status: form_contenteditable\ncount: 0\n"
        "status: form_div_inputs\ncount: 0\n"
    )


def test_form_fields_are_not_repeated_by_page_scan():
    handler, _ = _handler()
    email = FakeElement(attrs={"type": "email", "name": "email"})
    body = FakeElement("textarea", {"name": "body"})
    form = FakeElement("form", children={INPUTS: [email], "textarea": [body]})
    # Playwright returns new handles for every query, so the page-wide scan
    # sees different objects for the same elements.
    page = FakePage({
        "form": [form],
        INPUTS: [FakeElement(attrs={"type": "email", "name": "email"})],
        "textarea": [FakeElement("textarea", {"name": "body"})],
    })
    assert handler.detect_form_fields(page) == [
        FormField(selector='input[name="email"]', field_type="email", name="email"),
        FormField(selector='textarea[name="body"]', field_type="textarea", name="body"),
    ]


def test_radio_group_in_form_and_same_named_input_outside_it():
    handler, _ = _handler()
    radio = lambda: FakeElement(attrs={"type": "radio", "name": "plan"})  # noqa: E731
    form = FakeElement("form", children={INPUTS: [radio(), radio()]})
    outside = FakeElement(attrs={"type": "radio", "name": "plan"})
    page = FakePage({"form": [form], INPUTS: [radio(), radio(), outside]})
    fields = handler.detect_form_fields(page)
    # both radios from the form, plus the third one outside it
    assert [f.selector for f in fields] == ['input[name="plan"]'] * 3
