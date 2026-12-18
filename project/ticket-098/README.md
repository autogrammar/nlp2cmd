# Ticket 098: Use the custom patterns given to create_pipeline (PLF-163)

- **ID**: ticket-098
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-163. `create_pipeline(custom_patterns=...)` dropped its argument and
`RuleBasedPipeline(patterns=...)` stored it without using it, so a request with a custom
phrase gave "No intent detected". The patterns are now passed to the intent detector.

A phrase added to a built-in intent that already has many phrases can still stay below
the confidence threshold, because `nlp2cmd-intent` divides the matches by the number of
phrases of the intent. This is a separate defect.

## Acceptance criteria

- [x] AC-01: A request that matches only a custom pattern gives the command of its intent.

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

- 6 tests; 4 of them fail on the old code.
- The full suite passes (3418 tests).
