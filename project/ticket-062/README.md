# Ticket 062: Print debug messages only when debugging is enabled (PLF-150)

- **ID**: ticket-062
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-150. Five debug messages were printed to every user, without
`NLP2CMD_DEBUG`. Three of them, in `schema_fallback.py`, went to standard
output, where they could corrupt output that a script reads.

- `pipeline_runner_plans.py`: the message for each plan step uses `_debug`.
- `schema_fallback.py`: one message uses the module logger at debug level.
  The other two only repeated the log line after them and are removed.
- `run.py`: the message repeated the verbose log line before it and is removed.

## Acceptance criteria

- [x] AC-01: No debug message is printed unless debugging is enabled.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 64 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_no_unguarded_debug_prints.py` scans the syntax tree of every
  file in `src/nlp2cmd`. It reports the five messages on the previous code and
  none now.
