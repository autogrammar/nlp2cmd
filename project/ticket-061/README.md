# Ticket 061: Write valid JSON to .json output files (PLF-148)

- **ID**: ticket-061
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-148. A prompt that named `firmy.json` produced a file with one
text line per entry, which is not valid JSON. Both writers (`dom_actions/save.py`
and the legacy multi-action runner) now call `write_entries`:

- `.json` gets the list of complete extracted records, not only their
  addresses, with Polish characters kept readable.
- Every other extension still gets one line per entry.

## Acceptance criteria

- [x] AC-01: The `.json` file loads as JSON and equals the extracted records;
  text output is unchanged.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_browser_json_output.py` has 6 tests for both writers. The
  4 JSON tests fail on the previous code; the 2 text tests pass on both.
