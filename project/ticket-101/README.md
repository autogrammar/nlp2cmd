# Ticket 101: Run the edited command and respect the timeout (PLF-169, PLF-170)

- **ID**: ticket-101
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-169: after "e(dit)" the user entered and confirmed a new command, but nlp2cmd
ran the original one. The new method `confirm_command` returns the command to run. The
installation of Playwright uses it too.

Planfile PLF-170: `run_command` ignored the timeout while it showed the output, showed
lines late, used the processor without need after a program closed its output, and ended
with an error when the output was not valid UTF-8. It now reads both streams in threads.

Planfile PLF-145: `run_command` had a cyclomatic complexity of 50 and is now split into
small functions.

## Acceptance criteria

- [x] AC-01: The edited command runs, and a command that exceeds the timeout is stopped.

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
| Estimated effort | 54 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 42 new tests. The tests of the result, folder, environment, history and large output
  pass on both versions; the tests of the defects fail or never end on the old code.
- The full suite passes.
