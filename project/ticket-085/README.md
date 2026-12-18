# Ticket 085: Complete the 1.1.29 changelog (PLF-146)

- **ID**: ticket-085
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-146. The changelog for 1.1.29 ended at #129. It now also covers
the later fixes and has a release date. Changes that can surprise a user after
the update, such as stricter password matching, are in their own section.

## Acceptance criteria

- [x] AC-01: Each user-visible change since 1.1.28 has an entry, and the release date is set.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 40/100 |
| Complexity | M |
| Estimated effort | 40 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- Each entry was compared with the description of its pull request.
- The wheel built from main at #140 passes the installation check on Python 3.11 and 3.12.
