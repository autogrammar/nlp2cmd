# Ticket 102: Never change, escalate or delete without consent during recovery (PLF-171, PLF-172)

- **ID**: ticket-102
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-173: with `auto_confirm`, which the HTTP service also uses, `rm ./data.txt` for a
missing file was repeated with another file of the same name, and that file was deleted.
A path is now replaced without a question only in commands that only read.

Planfile PLF-171: after "Permission denied" the same command was started with `sudo`
without a question, an accepted comment such as "# Install 'jq'" was reported as success,
and a command that the validator had rejected was saved as validated. With `auto_confirm`,
proposed commands that need more rights, or remove or change something, are now only
shown.

Planfile PLF-172: commands and their output are shown literally. Before, "[info]"
disappeared, and a command with "[/y]" stopped the program.

Planfile PLF-145: `run_with_recovery` had a cyclomatic complexity of 54. It is split; the
highest value is now 20.

## Acceptance criteria

- [x] AC-01: Without a confirmation, recovery never deletes or changes a file that the user did not name.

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

- 54 new tests; the tests of the defects fail on the old code.
- A real `rm` of a missing file in a temporary folder: the other file stays.
- The old and the new version were compared on 60,000 random sessions with harmless
  commands. The only difference is that rejected commands are not saved.
- The full suite passes (3548 tests).
