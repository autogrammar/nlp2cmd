# Ticket 045: refactor(llm): split deterministic pre-check verdict rules (PLF-127)

- **ID**: ticket-045
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-127. Split
`LLMValidator._deterministic_pre_check` (radon CC 43) into helpers for
error-only handling, per-command signal verdicts (`ping`, `nmap`, `find`, `ls`,
`df/du`, `ps`) and general pattern verdicts while preserving exact verdicts,
reasons, scores and ordering.

## Acceptance criteria

- [x] AC-01: `_deterministic_pre_check` delegates to focused helpers with unchanged verdicts, reasons, scores and fall-through behavior.
- [x] AC-02: New characterization tests cover error-only/mixed, domain mismatch, ping/nmap/find/ls/df/ps, general IP/path/keyword and uncertain cases.
- [x] AC-03: Existing validator-hint tests and `project/governance-check.sh` pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
