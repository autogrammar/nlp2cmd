# Ticket 080: Verify literal browser arguments in the default test suite (PLF-146)

- **ID**: ticket-080
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-146 / #95. Make the release checks for PLF-142 repeatable under the normal Python test jobs. Reproduce the 5,688 additional plans used to verify quoted text, form searches, submission, press and save behavior. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No browser, network service, real user data, protected settings, tags or registry uploads.

## Acceptance criteria

- [x] AC-01: Demonstrate the legacy text corruption on the parent of the quote fix. Check 5,220 typing cases, 180 searches and 288 file arguments with no browser execution. Plan a submission only for the 2,700 cases requesting one.
- [x] AC-02: Verify the same plans on a clean wheel on Python 3.11 and 3.12. Confirm that each failure identifies the input. Verify the default test selection, Wellman and repository checks.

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
