# Ticket 093: Move ruff settings to the lint section (PLF-143)

- **ID**: ticket-093
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-143. Every ruff run warned that `select`, `ignore` and
`per-file-ignores` are deprecated at the top level. They are now in
`tool.ruff.lint`.

## Acceptance criteria

- [x] AC-01: Ruff reports the same findings as before, without the warning.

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

- Ruff 0.17.3 reports the same 17860 findings in `src`, `tests`, `examples`, `tools` and `scripts` before and after.
- The resolved settings are the same.
