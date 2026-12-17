# Ticket 030: Reduce _check_output complexity with characterization tests

- **ID**: ticket-030
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`_check_output` (radon CC 36, limit 15) is split into focused validation
helpers for returncode, line bounds, line regex, required substrings,
contains-any, forbidden substrings, warnings and non-empty output.
Characterization tests pin the existing behaviour first: empty specs,
returncode combinations, blank-line filtering, regex matches, substring
checks, stdout/stderr forbidden matches, warning-only findings and stable
violation ordering.

## Acceptance criteria

- [x] AC-01: `_check_output` is below complexity 15, the characterization tests pass before and after the change, and the post-execution checker unit tests pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_check_output` 36 → 4; helpers `_check_not_contains` 7,
`_check_contains_any` 6, `_check_line_bounds` 5, `_check_line_regex` 5,
`_check_contains` 5, `_check_warn_if_missing` 5, `_check_returncode` 4 and
`_check_non_empty` 3. The 10 new characterization tests pass on the previous
and refactored implementation; `tests/unit/test_post_execution_checker.py`
passes, 17 tests. `./project/governance-check.sh` passes.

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
