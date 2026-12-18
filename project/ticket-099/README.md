# Ticket 099: Use the shared clipboard function everywhere (PLF-165)

- **ID**: ticket-099
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-165. `SaveToFileAction` and `StepValidator.set_clipboard` had the same
defect as PLF-164: they waited for the error stream that `xclip` keeps open in the
background, so a successful copy ended with a timeout and was treated as failed. Both
now use the shared `copy_to_clipboard`. `set_clipboard` also tries `xsel` now.

## Acceptance criteria

- [x] AC-01: A copy with a program that stays in the background returns at once and is reported as copied.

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
| Estimated effort | 54 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 12 tests with replacement clipboard programs; 3 of them fail on the old code.
- The full suite passes (3424 tests).
