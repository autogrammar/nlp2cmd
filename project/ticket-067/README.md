# Ticket 067: Split the legacy multi-company extraction (PLF-132)

- **ID**: ticket-067
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-132. `_legacy_multi_extract_companies` had a cyclomatic complexity
of 113 in one method of 570 lines. It is now split into opening the listing,
waiting for links, collecting links, visiting profiles and reporting. No
function is above 10. The browser scripts differ only in indentation.

## Acceptance criteria

- [x] AC-01: The same page gives the same page calls, output, rows and result.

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

- `tests/unit/test_browser_multi_extract_companies.py` has 17 tests. They pass
  on the previous and the new code.
- The previous and the new code were run on 40,000 random page scenarios,
  including failing page calls, with no difference.
- One difference exists when printing to the console itself fails: the previous
  code then dropped or kept the current company depending on the message. The
  new code always drops it.
