# Ticket 048: Ignore __pycache__ under scripts/ (re-included by !scripts/**)

- **ID**: ticket-048
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

The governance unignore block added at the new-project 0.20.35 adoption
contains `!scripts/**`. That negation re-includes everything under
`scripts/`, including the `__pycache__/` directory that the general rule at
line 21 ignores. A full test run writes
`scripts/__pycache__/generate_intract_manifest.cpython-312.pyc`, and
`git add -A` in a ticket worktree then stages it. This happened in ticket-047
and failed the CI-mode scope and budget gates. This change re-ignores
`scripts/**/__pycache__/` right after the negation, as curllm ticket-028 did.

## Acceptance criteria

- [x] AC-01: `git check-ignore` ignores `.pyc` files under `scripts/`, and the scripts themselves stay tracked.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 40/100 |
| Complexity | M |
| Estimated effort | 40 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `git check-ignore -v scripts/__pycache__/x.cpython-312.pyc` now matches
  `scripts/**/__pycache__/`. Before, it matched the `!scripts/**` negation.
- `git ls-files scripts` is unchanged, and `git check-ignore` does not match
  any tracked script.
