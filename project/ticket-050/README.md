# Ticket 050: Split SessionPasswordStore.print_diagnosis into focused render helpers (PLF-131)

- **ID**: ticket-050
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-131. `project/analysis.toon.yaml` reported
`SessionPasswordStore.print_diagnosis` in
`src/nlp2cmd/automation/session_password_store.py` at radon CC 36
(limit 15).

The method now only orders the output. Private helpers render each part:

- `_print_backends` and `_backend_hint`: the backend lines and their hints.
- `_provider_status`, `_provider_login_cell` and `_provider_table`: the
  provider table.
- `_print_summary`: the counts and the suggestions for providers with no
  credentials.

The summary counts now come from the same status function as the table
icons. Before, they were three separate conditions that gave the same
result. The text, table layout and public interface are unchanged.

## Acceptance criteria

- [x] AC-01: Characterization tests pin the rendered output. The output is
  unchanged, and `print_diagnosis` drops to CC 2.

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

- `tests/unit/test_session_password_store_diagnosis.py` has 6
  characterization tests. They passed on the code before the refactor and
  pass after it. They cover:
  - backend hints;
  - the cells of the provider table, including the 25-character user cut;
  - the summary and the suggestions;
  - the verbose footer.
- The console output was also compared over 12 combinations: two backend
  sets, three provider lists, with and without verbose. The output before
  and after the refactor is byte-for-byte identical.
- radon: `print_diagnosis` dropped from E (36) to A (2), and every new
  helper is A (≤5).
