# Ticket 086: Remove the enhanced context detector (PLF-153)

- **ID**: ticket-086
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-153. With `NLP2CMD_USE_ENHANCED_CONTEXT=1` every command failed,
because the pipeline called a method that the detector does not have. The owner
decided to remove the feature. The pipeline no longer uses it, and the setting
has no effect. The argument `use_enhanced_context` of `RuleBasedPipeline` is
removed. The unused detector module follows in a separate ticket.

## Acceptance criteria

- [x] AC-01: Commands work when NLP2CMD_USE_ENHANCED_CONTEXT is set.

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

- A new test sets the variable and fails on the previous code.
- 1,455 phrases give the same results as before without the variable.
- The full suite passes (3367 tests).
