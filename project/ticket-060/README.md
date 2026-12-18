# Ticket 060: Keep form searches read-only in Polish and English (PLF-142)

- **ID**: ticket-060
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-142 / #91. Searching for a form in Polish and English must only explore. Preserve explicit requests to fill a form. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No live browsing, form interaction, automatic release or configuration changes to the host.

## Acceptance criteria

- [x] AC-01: Verify Polish, ASCII and English search requests for both site roots and deep links. No fill or submit action may be inferred.
- [x] AC-02: Check explicit fill actions and the older local keyword override, then run related browser tests and the managed checks.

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
| Estimated effort | 68 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
