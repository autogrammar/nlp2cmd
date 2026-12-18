# Ticket 079: Report missing arguments instead of incomplete commands (PLF-158)

- **ID**: ticket-079
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-158, part 1. Values that the request contains were recognized and
then lost: "usuń plik a.txt" gave `rm`, "chmod 644 notes.md" gave
`chmod {permissions}`, "describe pod api" described all pods.

They now reach the command. A file is used only when the whole request names
one file, so "delete all files except a.txt" never becomes `rm a.txt`.

Three wrong commands are fixed on the way: "skaluj deployment web do 3" scaled
to 1 replica, a namespace was passed without `-n` and so read as a second
name, and "delete pod nginx" listed the pods.

## Acceptance criteria

- [x] AC-01: A file, mode or resource name in the request is part of the command.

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

- `tests/unit/test_missing_arguments.py` has 24 tests. 18 of them fail on the
  previous code and all pass now.
- The full suite passes (3290 tests).
