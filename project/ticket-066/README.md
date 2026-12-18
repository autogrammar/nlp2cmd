# Ticket 066: Synchronize browser schema in installed wheels (PLF-151)

- **ID**: ticket-066
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-151 / #109. Keep a single source for the browser schema and verify company, article and save actions with installed packages outside the checkout. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No deletion, ownership changes, protected configuration, release tags or uploads.

## Acceptance criteria

- [x] AC-01: Fail on drift between the canonical browser schema and the packaged projection. Check company and article extraction, named outputs and search-only form discovery without opening a browser.
- [x] AC-02: Compare deterministic prompt plans with a clean installed wheel outside the checkout and run related regression and managed checks.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 87 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
