# Ticket 089: Assign the data directory to the application workstream

- **ID**: ticket-089
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

No workstream owned `data/**`, so a ticket could not change anything there. The
application code reads these files, so they now belong to the application
workstream, as `examples`, `benchmarks` and `tools` since #53. The owner asked for
the duplicate pattern files in this directory to be removed, which needs this
change first.

## Acceptance criteria

- [x] AC-01: The application workstream owns data/**.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- The manifest is valid JSON and differs in one entry.
