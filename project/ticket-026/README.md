# Ticket 026: Upgrade new-project adoption to the published 0.20.160 allocator

- **ID**: ticket-026
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Adopt the published `wellmanifest/new-project` 0.20.160 package over the
0.20.35 pin through the published `goal governance adopt` updater. The 0.20.35
allocator scaffolds tickets in the primary checkout without a worktree or
lease, which forced manual relocation for tickets 023 and 024 (PLF-111). The
upgrade replaces the managed governance files, updates the lock and the
`pyproject.toml` standard pin, and enables native linked-worktree allocation.
0.20.160 is the newest published release compatible with the protected
`NEW_PROJECT_RUNTIME_SHA` (d757476...) used by the governance workflow;
0.20.176 adds an `owner-decision` ticket-activity rule that the pinned runtime
rejects.

## Acceptance criteria

- [x] AC-01: `goal governance adopt --source-revision 2b2b470ab9c720cc5e613199ee19a60b0715b8c0 --upgrade` succeeded, the managed lock matches 0.20.160 and `./project/governance-check.sh` passes.

## Verification

`goal governance adopt` reported `adopted wellmanifest/new-project 0.20.160 at
2b2b470ab9c720cc5e613199ee19a60b0715b8c0`; 71 files changed, including
`.governance/manifest.lock.json` and the `pyproject.toml` standard pin. The
two pre-existing managed targets (`.governance/policy-dsl.lock.json`,
`.governance/policy_dsl_check.py`) are declared as exact-base takeovers in the
intent. `./project/governance-check.sh` passes and the smoke unit selection
`python3 -m pytest -q tests/unit/test_mcp_server.py` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
