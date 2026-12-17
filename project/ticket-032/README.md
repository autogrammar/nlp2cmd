# Ticket 032: Reduce ShellValidator.validate complexity with characterization tests

- **ID**: ticket-032
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`ShellValidator.validate` (radon CC 31, limit 15) is split into focused private
checks for dangerous commands, sudo, rm wildcards, pipe-to-shell, eval,
injection patterns, permission changes, kill signals, system paths, background
jobs and path traversal, with syntax validation still applied last.
Characterization tests pin the existing messages, casing quirks, suggestion
lists and error/warning ordering.

## Acceptance criteria

- [x] AC-01: `ShellValidator.validate` is below complexity 15, the characterization tests pass before and after the change, and the shell-validator unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `ShellValidator.validate` 31 → 1; helpers `_check_system_paths` 5,
`_check_injection_patterns` 4, `_check_permission_changes` 4, `_check_kill` 4,
`_check_background_job` 4, `_check_dangerous_commands` 3, `_check_sudo` 3,
`_check_rm_wildcard` 3, `_check_pipe_to_shell` 3, `_check_path_traversal` 3 and
`_check_eval` 2. The 14 new characterization tests (20 cases) pass on the
previous and refactored implementation; the validator selection passes,
73 tests. `./project/governance-check.sh` passes.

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
