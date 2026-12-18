# Ticket 056: Save to the file name given after save as or in quotes (PLF-140)

- **ID**: ticket-056
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-140. The prompt `pobierz firmy z katalog.pl i zapisz jako
"firmy.json"` gave a plan without a save action, so the data was lost with no
error. The fallback for quoted names used doubled backslashes in a raw string
and never matched. `save as out.csv` without quotes was lost the same way.

Correcting the old pattern alone would be wrong: it accepted any quoted dotted
name, so `wpisz w pole: "example.com"` would start saving a file. The new
fallback needs a save verb in the same clause, followed by a quoted name or by
`as` / `jako` and a name.

## Acceptance criteria

- [x] AC-01: Names after `save as` / `zapisz jako` and quoted names after a
  save verb give a save action. Other dotted names do not.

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

- `tests/unit/test_browser_save_filename.py` has 12 tests. Six fail on the
  previous code; the other six guard against false matches and pass on both.
- The plans for the 20,487 prompts compared in ticket-053 are unchanged.
