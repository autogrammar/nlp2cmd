# Ticket 070: Set the version to 1.1.29 (PLF-146)

- **ID**: ticket-070
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-146. PyPI has served 1.1.28 since 2026-10-18, and `main` still
declared the same version although it contains later fixes. `VERSION`,
`pyproject.toml` and the `nlp2cmd` entry in `uv.lock` now say 1.1.29.

## Acceptance criteria

- [x] AC-01: The three version files agree, and the installed wheel reports
  1.1.29.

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
| Estimated effort | 46 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- The wheel built from this branch passes `scripts/check_installed_wheel.py` in
  clean Python 3.11 and 3.12 environments, and `nlp2cmd --version` prints 1.1.29.
- A wheel built from `main` at f1ef64a gives the same browser plans as the
  repository for all 20,487 test prompts.
- The full suite passes (3000 tests).
- `uv lock --check` cannot run in a ticket worktree, because the lock refers to
  sibling repositories by relative path. Only the version line changed.
