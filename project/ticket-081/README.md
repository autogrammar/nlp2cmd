# Ticket 081: Check the open page before typing a saved password (PLF-159)

- **ID**: ticket-081
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-159, part 2, after #133. The login step chose a password by the
name of the service and typed it into whatever page was open. After a redirect
or a wrong address, that could be another website. It now compares the saved
login with the address of the open page. If they differ, it asks the user to
log in manually, as it does when no password is saved.

## Acceptance criteria

- [x] AC-01: A saved password is not typed on another website.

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
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_login_page_check.py` has 7 tests. 4 of them fail on the
  previous code and all pass now.
- The full suite passes (3297 tests).
