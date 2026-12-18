# Ticket 096: Split RuleBasedPipeline.process (PLF-145)

- **ID**: ticket-096
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-145. `RuleBasedPipeline.process` handles every request and had a
cyclomatic complexity of 54. It is now split: `_Request` decides the route once,
`_use_plan` handles plans of several steps and `_use_single_command` handles one
command. No function in this path is above 10. The behaviour does not change.

## Acceptance criteria

- [x] AC-01: Every request gives the same result as before.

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

- 22 characterization tests were written first. They pass on both versions.
- Both versions were run on 200,000 random cases, including errors in each step,
  without a difference. Each of 7 errors inserted on purpose was detected.
- The full suite passes (3393 tests).
