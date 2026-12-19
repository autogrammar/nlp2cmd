# Ticket 104: Remove the correction of delete requests that the detector now handles (PLF-160)

- **ID**: ticket-104
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-19

## Goal and scope

Planfile PLF-160. nlp2cmd changed `kubernetes/get` to `delete` itself for requests such as
"usuń pod nginx", because the detector looked only at the resource name. nlp2cmd now
requires nlp2cmd-intent 0.1.3, which reads the verb, so the correction is removed.

## Acceptance criteria

- [x] AC-01: Delete requests give the same commands without the correction.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 3,360 delete requests give identical results before and after the change with
  nlp2cmd-intent 0.1.3.
- The unit tests pass, except three that need Playwright, which is missing in this clean
  environment; they fail there on main as well and pass where it is installed.
