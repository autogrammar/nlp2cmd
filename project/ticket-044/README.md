# Ticket 044: refactor(validators): split DockerValidator.validate into rule helpers (PLF-126)

- **ID**: ticket-044
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-126. Split
`DockerValidator.validate` (radon CC 50) into focused helpers for root-user,
build-context, publish-port, image-name, privileged, network, mount and
image-tag rules while preserving exact messages, ordering and results.

## Acceptance criteria

- [x] AC-01: `validate` delegates rules to helpers with unchanged error, warning and suggestion ordering.
- [x] AC-02: Characterization tests cover non-docker errors, Dockerfile, port/image error order, warning/suggestion order and build/rm/kill warnings.
- [x] AC-03: Existing Docker validator tests and `project/governance-check.sh` pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
