# Ticket 026: Upgrade new-project adoption to the published 0.20.176 allocator

- **ID**: ticket-026
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Adopt the published `wellmanifest/new-project` 0.20.176 package over the
0.20.35 pin through the published `goal governance adopt` updater. The 0.20.35
allocator scaffolds tickets in the primary checkout without a worktree or
lease, which forced manual relocation for tickets 023 and 024 (PLF-111). The
upgrade replaces the managed governance files, updates the lock and the
`pyproject.toml` standard pin, and enables native linked-worktree allocation.

## Acceptance criteria

- [x] AC-01: `goal governance adopt --source-revision fbb3607dee7f8048f9b960e6d38a3d64dfb49949 --upgrade` succeeded, the managed lock matches 0.20.176 and `./project/governance-check.sh` passes.

## Verification

`goal governance adopt` reported `adopted wellmanifest/new-project 0.20.176 at
fbb3607dee7f8048f9b960e6d38a3d64dfb49949`; 99 managed/ordinary files changed,
including `.governance/manifest.lock.json` and the `pyproject.toml` standard
pin. `./project/governance-check.sh` passes and the smoke unit selection
`python3 -m pytest -q tests/unit/test_mcp_server.py` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
