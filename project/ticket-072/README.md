# Ticket 072: Run every action plan with the modular engine and remove the old one (PLF-133)

- **ID**: ticket-072
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-133. `execute_action_plan` had a cyclomatic complexity of 168. The
CLI no longer used it: `execute_action_plan_dispatch` runs `PlanExecutor` and
fell back to the old method only on `NotImplementedError`, which cannot occur
when the runner passes its callbacks.

`execute_action_plan` now runs `PlanExecutor` as well, and
`execute_action_plan_dispatch` is a second name for it. The old engine and its
helpers are removed, 884 lines in total.

Programs that call `execute_action_plan` directly now also get what the CLI
does: saved execution records (`NLP2CMD_SAVE_EXECUTION_RECORD=0` turns them
off) and the optional Intract gate.

## Acceptance criteria

- [x] AC-01: Both method names run the modular engine with the runner callbacks.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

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

## Verification

- The old and the new engine were run on 4,000 random plans with a fake
  browser. Page calls, variables and results agree, with two exceptions:
  - If no replacement step is valid, the failed step is now retried. This was
    decided in ticket-071.
  - A step replaced after its post-check is called `ok_fallback` instead of
    `fallback_injected`, which also changes the list of successful steps sent
    to the fallback engine (PLF-157).
- `tests/unit/test_plan_engine_single.py` has 6 tests.
- The full suite passes (3145 tests).
