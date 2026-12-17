# Ticket 034: Fix undefined names in 11 nlp2cmd runtime paths (find_form, doctor, ...)

- **ID**: ticket-034
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Fix Planfile PLF-122. `ruff --select F821` found undefined names on runtime
paths in 11 `src` modules:

- `SiteExplorer.find_form()` read `content_type`, a name copied from
  `find_content` that should have been its `intent` parameter. The read sits
  in a `try` block with only a `finally`, so every call raised `NameError`.
  `_DEBUG` was also not imported.
- `Orchestrator.plan()` called `_parse_json` without importing it. Its
  `except Exception` turned the `NameError` into a silent heuristic fallback,
  so the LLM plan was never used.
- `dom_actions/forms` used `SiteExplorer` without importing it, and the
  `except` block hid the failure.
- `cli doctor` lacked `shutil`, `socket`, `subprocess` and `time`. `display`
  lacked `Panel`, `dynamic_generator` lacked `re`, `step_orchestrator` lacked
  `Path`, the schema registry lacked `json` and `CommandSchema`, the browser
  adapter lacked `urlparse`, and the drawing skills lacked their prompt and
  selector constants.

This change adds the imports. Where a cycle exists, the import is local:
`_parse_json` from `engine` and `SiteExplorer` in `dom_actions`. `find_form`
now uses its `intent`. The 4 annotation-only cases under
`from __future__ import annotations` are out of scope.

## Acceptance criteria

- [x] AC-01: ruff F821 is clean for the 11 modules, `find_form()` honours its intent, and `Orchestrator.plan()` uses the LLM plan.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 72/100 |
| Complexity | L |
| Estimated effort | 95 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

There are 15 new tests in `tests/unit/test_undefined_names.py`. All 15 fail
on the previous code and pass with the fix. They include behaviour tests:
`find_form()` with a fake page and explorer, and `Orchestrator.plan()` with a
fake router. The 15 existing test files that cover these modules pass: 633
tests.
