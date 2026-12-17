# Ticket 037: refactor(examples): split _detect_intent into pattern table (STARTER-005)

- **ID**: ticket-037
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-005 (PLF-124 ownership unblock).
Replace the nine duplicated pattern loops in `NLCommandParser._detect_intent`
with an ordered `INTENT_PATTERNS` table while preserving intent precedence:
deploy, configure, scale, status, logs, test, monitor, restart, stop, unknown.

## Acceptance criteria

- [x] AC-01: `_detect_intent` delegates to an ordered pattern table; intent precedence and matching behavior are unchanged.
- [x] AC-02: Regression tests cover every intent, unknown input and overlapping keywords; `project/governance-check.sh` passes.
- [x] AC-03: No production code outside the example module is changed.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
