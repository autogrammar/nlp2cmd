# Ticket 043: refactor(validators): split KubernetesValidator.validate into rule helpers (PLF-125)

- **ID**: ticket-043
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-125. Split
`KubernetesValidator.validate` (radon CC 58) into focused helpers for manifest
detection, namespace extraction, delete/get/scale checks, warnings and
namespace suggestions while preserving exact messages, order and results.

## Acceptance criteria

- [x] AC-01: `validate` delegates validation rules to small helpers with unchanged error, warning and suggestion ordering.
- [x] AC-02: Characterization tests cover manifests, delete safety, replica parsing, warning order, logs and port-forward/PF paths.
- [x] AC-03: Existing k8s validator tests and `project/governance-check.sh` pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
