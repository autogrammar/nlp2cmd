# Ticket 069: Keep example package metadata in sync with nlp2cmd (PLF-146)

- **ID**: ticket-069
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-146 / #95. Make the example package report the active nlp2cmd version without loading demo scripts. A static example version would fail GOV-VERSION-001 at the next bump. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No release, uploads, dependency changes or protected edits.

## Acceptance criteria

- [x] AC-01: Import the example metadata with no demo modules loaded and verify the source version against the project metadata.
- [x] AC-02: Check that a different active nlp2cmd version is reflected without changing an example literal. Run the existing version tests and the managed checks.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 64/100 |
| Complexity | M |
| Estimated effort | 59 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
