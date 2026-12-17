# Ticket 024: Reduce _run_shell complexity with characterization tests (STARTER-010)

- **ID**: ticket-024
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Planfile STARTER-010 flagged `ShellExecutionMixin._run_shell` at cyclomatic
complexity 27 (limit 15). It had no direct tests, so characterization tests come
first. They cover empty commands, shell-expansion and safety-policy blocks,
confirmation from both policies, dry run, success, failure with stderr or only a
return code, recovery through resource discovery, the three-attempt limit, and
disabled discovery.

The method is then split into admission, discovery lookup, recovery and result
helpers with unchanged behaviour.

## Acceptance criteria

- [x] AC-01: `_run_shell` is at or below complexity 15 and the characterization tests pass before and after the change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_run_shell` 27 → 10. The new helpers are at most 10:
`_admit_shell_command` 10, `_recover_shell_argv` 5, `_shell_result` 3 and
`_shell_resource_discovery` 2. The 11 characterization tests pass on the
previous implementation and on the refactored one. The wider unit selection
`-k "pipeline or shell or runner"` passes, 116 tests. The module's ruff findings
are unchanged (25 pre-existing).
