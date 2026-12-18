# Ticket 092: Remove the duplicate command patterns from data/ (PLF-154)

- **ID**: ticket-092
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-154. `data/patterns.json` and `data/templates.json` were older copies
of files in the package. Inside the repository they were merged over the package,
so a command could work there and fail after installation. #139 moved the missing
entries to the package. The copies are now removed, and `examples/Makefile` uses
the package file.

The test that compared both copies could not run from the 1.1.29 source archive,
which has no `data/patterns.json`. It is replaced by a test that no second copy
exists.

## Acceptance criteria

- [x] AC-01: The repository has one patterns.json and one templates.json.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 61 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 1,455 phrases give the same results in the repository before and after the change.
- The full suite passes (3368 tests).
