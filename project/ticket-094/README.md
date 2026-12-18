# Ticket 094: Set the version to 1.1.30 (PLF-162)

- **ID**: ticket-094
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-162. PyPI serves 1.1.29, and `main` still declares the same
version although it contains later fixes: the enhanced context removal (#142,
#143, #145), the data directory workstream assignment (#144), the single copy
of the command patterns (#147) and the ruff lint section (#148). `VERSION`,
`pyproject.toml` and the `nlp2cmd` entry in `uv.lock` now say 1.1.30.

## Acceptance criteria

- [x] AC-01: The three version files agree, and the installed wheel reports
  1.1.30.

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

- `uv build --wheel` produces `nlp2cmd-1.1.30-py3-none-any.whl`, and
  `scripts/check_installed_wheel.py` passes in clean Python 3.11 and 3.12
  environments.
- `nlp2cmd --version` prints 1.1.30.
- `uv lock --check` cannot run in a ticket worktree, because the lock refers to
  sibling repositories by relative path. Only the version line changed.
- The full test suite passes.
