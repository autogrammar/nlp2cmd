# Ticket 073: Split the run mode of the CLI (PLF-135)

- **ID**: ticket-073
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-135. `handle_run_mode` had a cyclomatic complexity of 183 in one
function of 750 lines, the highest in the project. It is now split into
history, command generation, multi-step plans, SQL and shell, and browser
automation. No new function is above 14.

One block is removed on purpose. With `--auto-repair`, a command that failed
generation was run in a shell without asking, to read its error message. Today
such a command is only an `echo` placeholder, so the block had no effect, but
it would run any failed command that the generator returns later.

## Acceptance criteria

- [x] AC-01: The same input gives the same prompts, messages and actions.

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

- The previous and the new code were run on 60,000 random inputs with every
  dependency replaced, covering all 20 status messages, with no difference.
  Each of 4 errors inserted on purpose was detected.
- `tests/unit/test_cli_run_mode.py` has 19 tests, which pass on both versions.
- The full suite passes (3164 tests).
