# Ticket 052: Stop detect_form_fields from returning form fields twice (PLF-139)

- **ID**: ticket-052
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-139. `FormHandler.detect_form_fields` first scans the inputs
and textareas inside the first ten `<form>` elements. It then scans the
whole page with the same selectors and did not skip what it had already
found, so every field inside a form came back twice. As a result:

- `interactive_fill` listed each such field twice and asked for its value
  twice;
- `fill_form` reported an inflated `fields_detected`.

`automatic_fill` was not affected, because its values are keyed by selector.

Playwright returns a new element handle for every query, so the repeats
cannot be found by object identity. The page-wide input and textarea scan
now goes into a separate list, and `_without_form_scope_repeats` drops one
entry for each form-scope field with the same selector:

- A radio group inside a form loses exactly its repeats.
- A same-named input outside the form stays.

The form fields still come first. The debug log and the other element kinds
are unchanged.

## Acceptance criteria

- [x] AC-01: Each input and textarea inside a form is returned once.
  Same-selector fields outside the form are kept.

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

- `tests/unit/test_form_handler_detect_fields.py` (PLF-130) has 9 tests:
  - The expected field list in the characterization test no longer
    contains the three repeats.
  - A new test checks that a form's fields are not repeated when the page
    scan returns fresh handles.
  - A new test checks that a two-radio group in a form plus a same-named
    radio outside it gives exactly three fields.
- These 3 tests fail on the previous code. The other 6 tests pass on both
  versions, including the complete debug log.
