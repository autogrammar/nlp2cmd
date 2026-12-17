# Ticket 040: refactor(benchmarks): extract learning benchmark helpers (STARTER-014)

- **ID**: ticket-040
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-014. Split
`run_learning_benchmark` into focused helpers for query collection, cache reset,
round execution and summary calculation while preserving seeded shuffle order,
logging, result schema and speedup semantics.

## Acceptance criteria

- [x] AC-01: `run_learning_benchmark` delegates to helpers; round labels, seeded shuffle, counts and output schema are unchanged.
- [x] AC-02: Regression tests cover result schema, cache-hit/LLM accounting and summary math; `project/governance-check.sh` passes.
- [x] AC-03: Only the benchmark runner and its regression tests change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
