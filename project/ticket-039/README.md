# Ticket 039: refactor(examples): extract API key prompt expectation checks (STARTER-015)

- **ID**: ticket-039
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-015. Extract the repeated
expectation branches from `test_prompt` into an ordered
`EXPECTED_ACTION_CHECKS` table and `_prompt_errors` helper, reducing complexity
while preserving error messages, order, heuristic rejection and output shape.

## Acceptance criteria

- [x] AC-01: `test_prompt` delegates expectation checks to a table-driven helper with unchanged messages and error ordering.
- [x] AC-02: Regression tests cover create/save/firefox expectations, successful resolution and heuristic rejection; `project/governance-check.sh` passes.
- [x] AC-03: Public return fields and verbose output structure remain unchanged.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
