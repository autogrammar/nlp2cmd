# Ticket 059: Save to output paths with a directory (PLF-149)

- **ID**: ticket-059
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-149. Browser prompts accepted only a bare output file name.
`zapisz do pliku ~/firmy.csv` saved to `katalog_pl_data.csv` in the current
directory, and a path before the address was opened as the URL.

- Relative, absolute and home paths are accepted after `do pliku`, `to file`,
  `jako` and `as`. Names with spaces work in quotes.
- The URL search skips the whole output path.
- Both writers (`dom_actions/save.py` and the legacy multi-action runner)
  expand `~` and create missing directories. The data may come from a long
  extraction, so a missing directory must not lose it.
- `zapisz artykuł z example.com jako a.txt` now saves as well. ticket-056
  missed this word order, because it stopped at the source.

## Acceptance criteria

- [x] AC-01: The file is saved at the path named in the prompt, and that path is
  never used as the address.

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
| Estimated effort | 60 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_browser_output_path.py` has 17 tests. 13 fail on the
  previous code; the other four cover addresses and the new helper.
- The plans for the 20,487 prompts compared in ticket-053 are the same as
  before this change.
