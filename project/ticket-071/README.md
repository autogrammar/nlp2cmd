# Ticket 071: Restore tab switching and step filtering in the plan engine

- **ID**: ticket-071
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-156. The CLI has run action plans with the modular `PlanExecutor`
since 2026-03-30. Compared with the engine it replaced, it had lost four
behaviours, which are restored:

- Steps after `new_tab` run in the new tab. Before, "otwórz 2 taby google.com
  github.com" loaded the second page over the first one.
- Steps proposed by the fallback engine pass the same filter as before, so
  `save_env` with an empty or `UNKNOWN` variable name is dropped. If no valid
  step is left, the failed step is retried instead of being reported as handled.
- The question about video recording is asked once.
- A step with a failed pre-check is reported as `warning_pre`, not `ok`.

## Acceptance criteria

- [x] AC-01: Each of the four behaviours has a test that fails on the previous code.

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

- `tests/unit/test_plan_engine_regressions.py` has 6 tests with a fake browser.
  The 5 tests written before the fix failed on the previous code.
- The full suite passes (3026 tests).
