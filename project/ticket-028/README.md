# Ticket 028: Reduce _run_dom_multi_action_dispatch complexity with characterization tests (STARTER-009)

- **ID**: ticket-028
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

`BrowserDispatchMixin._run_dom_multi_action_dispatch` (radon CC 15, limit 15) is
split into session preparation, video configuration, action sequence, single
action dispatch and browser cleanup helpers. Characterization tests pin the
existing behaviour first: URL validation, dry run, Playwright import failure,
action dispatch and URL updates, stop-on-should-continue, failure/fallback
results, exception handling, browser closing and video recording options.

## Acceptance criteria

- [x] AC-01: `_run_dom_multi_action_dispatch` is below complexity 15, the characterization tests pass before and after the change, and the dispatch/dom unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_run_dom_multi_action_dispatch` 15 → 5; helpers
`_dispatch_action_sequence` 6, `_configure_dispatch_video` 4,
`_dispatch_browser_actions` 3, `_dispatch_single_action` 2 and
`_prepare_dispatch_session` 1. The 10 new characterization tests pass on the
previous and refactored implementation; `tests/unit/test_browser_dispatch.py`
plus `tests/unit/test_dom_actions.py` pass, 27 tests.
`./project/governance-check.sh` passes.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
