# Ticket 038: refactor(examples): simplify PDF search intent rules (STARTER-007)

- **ID**: ticket-038
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for STARTER-007. Replace the lambda condition
pair list in `MockPolishPDFSearchLLM._get_command_for_query` with an ordered
`COMMAND_RULES` keyword table and reduce method cyclomatic complexity while
preserving query matching precedence and generated commands.

## Acceptance criteria

- [x] AC-01: Ordered keyword/command rules replace inline condition lambdas; precedence and fallback behavior are unchanged.
- [x] AC-02: Regression tests cover every rule, overlapping precedence and helper commands; `project/governance-check.sh` passes.
- [x] AC-03: Only the example module and its regression tests change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
