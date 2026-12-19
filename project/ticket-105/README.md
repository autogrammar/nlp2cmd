# Ticket 105: Fill, type, click, press and submit again in browser plans

- **ID**: ticket-105
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-19

## Goal and scope

The refactoring 4d57de2 (2026-02-27) removed code from the browser runner, but plans still
use it.

- PLF-174: `fill_form` looked for the fields, filled nothing and reported success. It fills
  the form again. If no field can be filled, the step fails and nothing is sent.
- PLF-175: `type`, `click`, `press` and `submit` gave "Unsupported action". They work again.
  `submit` uses the button of the filled form, not the first one on the page, such as the
  search. Text for a given field is never typed into another one. A click needs a
  confirmation, as it already does in a single step.
- PLF-176: a form with a field named `email` or `url` was ignored as a comment form.
- PLF-145: `_legacy_multi_fill_form` had a cyclomatic complexity of 52. It is split; the
  highest value is now 9.

`extract_article` was lost in the same refactoring and stays open in PLF-175.

## Acceptance criteria

- [x] AC-01: A plan fills a form, sends that form and reports a failure if no field was filled.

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
| Estimated effort | 60 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 28 new tests.
- Real browser, local page with a search form and a contact form: on main the fields stay
  empty and the step reports success; now the contact form is filled and sent.
- The full suite passes with the released nlp2cmd-intent. Six tests of delete requests need
  version 0.1.3, which nlp2cmd already requires.
