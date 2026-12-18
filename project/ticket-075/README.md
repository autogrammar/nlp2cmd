# Ticket 075: Simplify form filling and credential lookup (PLF-144)

- **ID**: ticket-075
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-144. `FormHandler.fill_form` (complexity 27) had three copies of
the fallback that types text when filling fails. `get_credentials` (complexity
17) had the same search written once for KeePassXC and once for Bitwarden. Each
now uses one helper, and no function involved is above 8.

## Acceptance criteria

- [x] AC-01: Forms are filled and credentials are found as before.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | L |
| Estimated effort | 61 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_fill_form_and_credentials.py` has 16 tests, which pass on
  the previous and the new code.
- The full suite passes (3164 tests).
