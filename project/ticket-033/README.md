# Ticket 033: Reduce DecisionRouter._load_config_from_data complexity with characterization tests

- **ID**: ticket-033
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`DecisionRouter._load_config_from_data` (radon CC 34, limit 15) is split into
candidate-path discovery, guarded JSON reading, list sanitization, threshold
validation and intent-action-map application helpers. Characterization tests
pin candidate skip/failure handling, invalid JSON/non-dict payloads, list
filtering (including retained whitespace), threshold boundaries, mapping
trimming and default preservation.

## Acceptance criteria

- [x] AC-01: `_load_config_from_data` is below complexity 15, the characterization tests pass before and after the change, and the router unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_load_config_from_data` 34 → 3; helpers
`_apply_router_config_intent_map` 7, `_find_router_config_path` 5,
`_apply_router_config_lists` 5, `_sanitize_config_list` 5,
`_apply_router_config_thresholds` 5, `_read_router_config` 3,
`_router_config_candidate_paths` 2 and `_apply_router_config` 1. The 8 new
characterization tests pass on the previous and refactored implementation;
`test_router.py` plus the new loader file pass, 30 tests.
`./project/governance-check.sh` passes.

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
