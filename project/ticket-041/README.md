# Ticket 041: refactor(examples): extract autonomous drawing fix loop helpers (STARTER-013)

- **ID**: ticket-041
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-013. Extract the iterative
redraw/re-validate loop and result assembly from `run_autonomous` into
`_apply_fix_loop`, `_build_result` and `_result_icon` helpers, reducing
cyclomatic complexity while preserving pipeline behavior, screenshots,
iteration counts and output fields.

## Acceptance criteria

- [x] AC-01: `run_autonomous` delegates the fix loop and result construction to helpers; iteration/output behavior is unchanged.
- [x] AC-02: Regression tests cover a successful fix loop and no-action break path; `project/governance-check.sh` passes.
- [x] AC-03: Only the autonomous drawing example and its regression tests change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
