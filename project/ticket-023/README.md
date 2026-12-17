# Ticket 023: Retire pfix from the uv lockfile

- **ID**: ticket-023
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Complete PLF-101 (pfix tool retired). Commit ca80e99 already removed pfix from
`pyproject.toml`, but `uv.lock` was never refreshed, so it still pinned pfix in
the nlp2cmd `dev` extra. It also kept the Python 3.10 forks and the old
`../../oqlos/vql` source, and `uv lock --check` failed.

Regenerate `uv.lock` from the current `pyproject.toml` with `uv lock` (no
`--upgrade`). The lock must be produced from the primary checkout layout,
because the `[tool.uv.sources]` paths (`../vql`, `../nlp2dsl/...`) are relative
to the sibling repositories.

## Acceptance criteria

- [x] AC-01: nlp2cmd itself no longer declares pfix in `uv.lock`, and the lock
  matches `pyproject.toml`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.


## Verification

`uv lock` resolved 204 packages. pfix remains only as a transitive requirement of
`clickmd` and `testql`, which this repository does not own. The lock now records
`requires-python >= 3.11`, the `../vql` source and the already declared
`subactor-subllm`, with no `--upgrade`. `koru.yaml` (globally ignored local
configuration) and the generated `SUMD.md`, `SUMR.md`, `app.doql.less` and
`local.dev.txt` are out of scope.
