# Ticket 068: Compare host names in the company website filter (PLF-155)

- **ID**: ticket-068
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-155. Four copies of the company website filter looked for a blocked
domain anywhere in the address. The entry `x.com` therefore rejected every
domain that ends in "x.com", such as `budmex.com` or `fedex.com`, and these
companies were saved without a website.

`utils/company_website.py` now compares the host name with the blocked domain
and its subdomains. It holds one list: the two lists that existed before,
combined. Link shorteners are now also skipped when saving, and the two Google
policy sites also during extraction.

## Acceptance criteria

- [x] AC-01: Companies on `budmex.com` or `fedex.com` keep their website, and
  platforms and their subdomains are still rejected.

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
| Estimated effort | 63 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_company_website_filter.py` has 20 tests for both extraction
  paths and both save paths. 10 of them fail on the previous code.
- The full suite passes (3011 tests).
