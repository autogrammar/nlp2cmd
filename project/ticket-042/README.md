# Ticket 042: refactor(examples): extract visual validator report and correction helpers (STARTER-011)

- **ID**: ticket-042
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-011. Extract report rendering,
iterative correction and output assembly from `draw_and_validate` into
`_print_validation_report`, `_apply_corrections` and `_build_output`, reducing
cyclomatic complexity while preserving logging, correction iterations, saved
report JSON and return fields.

## Acceptance criteria

- [x] AC-01: `draw_and_validate` delegates report display, corrections and output construction to helpers with unchanged behavior.
- [x] AC-02: Regression tests cover correction flow, saved report and helper output fields; `project/governance-check.sh` passes.
- [x] AC-03: Only the visual validator example and its regression tests change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
