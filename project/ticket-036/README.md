# Ticket 036: chore(governance): assign examples/benchmarks/tools ownership after branch reconciliation

- **ID**: ticket-036
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-124 in autogrammar/nlp2cmd. Reconcile
the stale local branch refs that produced `GOV-WORK-START-001
unassigned-branch-delta` (preserved/local-main-ticket-003-e136233, the
squash-merged ticket/026-new-project-upgrade and ticket/022-cli-version-provenance):
evidence, unique patches and archive tags were recorded under
`.subactor/recovery/branch-reconciliation-20261217/` before deleting only the
local branch refs. The latter two PRs (#42 and #38) have identical final trees to
commits `9654f61` and `ce9c90c` on main. Assign `examples/**`, `benchmarks/**` and `tools/**` to the
application workstream and remove the superseded governance-only exception for
`examples/04_domain_specific/__init__.py`.

## Acceptance criteria

- [x] AC-01: Branch lifecycle evidence and recoverability (archive tags + patches + SHA-256) exist before local stale refs are retired.
- [x] AC-02: `examples/**`, `benchmarks/**` and `tools/**` belong to application workstream; no unowned paths remain for STARTER-005/007/011/013/014/015.
- [x] AC-03: `work_start_check --workstream governance` reaches `NEW_TICKET_CANDIDATE` and governance checks pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
