# Ticket 084: Report a step with injected replacement steps correctly (PLF-157)

- **ID**: ticket-084
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-157. When a step failed its check and the fallback added
replacement steps, the step was reported as `ok_fallback`. The next fallback
request then told the LLM that this step had succeeded. It is now reported as
`fallback_injected`, as after an exception. `ok_fallback` stays for a fallback
that finds the value itself.

## Acceptance criteria

- [x] AC-01: A step with replacement steps has the status fallback_injected.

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

- 3 new test cases cover each result of the fallback. The case with replacement
  steps fails on the previous code.
- The full suite passes (3324 tests).
