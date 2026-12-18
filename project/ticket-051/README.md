# Ticket 051: Split FormHandler.detect_form_fields into focused scan helpers (PLF-130)

- **ID**: ticket-051
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-130. `project/analysis.toon.yaml` reported
`FormHandler.detect_form_fields` in `src/nlp2cmd/web_schema/form_handler.py`
at radon CC 37 (limit 15).

The method now only orders the scan. Each element kind has its own helper:

- `_scan_forms`: inputs and textareas inside the first ten `<form>`
  elements.
- `_scan_inputs` and `_scan_textareas`: the same loops, reused for the
  form scope and the page-wide scan.
- `_scan_content_editables`, `_scan_div_inputs` and `_scan_selects`.

The former nested closures `_css_path` and `_add_field` are now
module-level functions: `_css_path`, `_text_field_selector`,
`_append_text_field`, `_label_for` and `_first_selector`. The two copies of
the input and textarea loops became one.

Exception handling is unchanged:

- A failed label lookup clears the label of an input or textarea.
- A failure on any other element skips that element.
- A failed page-wide query still raises.

The page-wide scan still repeats the inputs found inside `<form>`. That is
existing behaviour, and the tests pin it. Changing it would be a behaviour
change outside this refactor.

## Acceptance criteria

- [x] AC-01: Characterization tests pin the detected fields, their order and
  the debug log. They are unchanged, and `detect_form_fields` drops to CC 1.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_form_handler_detect_fields.py` has 7 characterization
  tests built on a fake Playwright page. They passed on the code before
  the refactor and pass after it. They cover:
  - 17 fields across every element kind, including the repeated `<form>`
    inputs;
  - the complete debug log;
  - the fallback when the `form` query fails;
  - a form whose child query fails;
  - a failed label lookup;
  - the 10-form limit;
  - an empty page.
- radon: `detect_form_fields` dropped from E (37) to A (1). The largest
  helper is `_scan_selects` at B (7).
