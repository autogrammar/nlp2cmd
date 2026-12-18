# Ticket 058: Do not open the output file name as the URL (PLF-147)

- **ID**: ticket-058
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-147. `BrowserAdapter._extract_url` returned the first dotted
token in the prompt. `zapisz do pliku firmy.txt artykuł z example.com`
therefore opened `https://firmy.txt`.

The method now skips the token that `_extract_save_filename` returns. When the
prompt contains only a file name and no address, no plan is generated, as for
any other prompt without an address. The CLI fallback that opens a page without
Playwright uses the same method.

## Acceptance criteria

- [x] AC-01: The address is found in both word orders, and a bare output file name
  is never used as the address.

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

- `tests/unit/test_browser_url_extraction.py` has 8 tests. Five fail on the
  previous code; the other three check that usual addresses still work.
- Of the 20,487 prompts compared in ticket-053, 2,048 changed. All of them
  contain `wynik.csv` and no address; they used to open `https://wynik.csv`
  and now give no plan.
