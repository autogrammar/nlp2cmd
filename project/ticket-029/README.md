# Ticket 029: Reduce RegexEntityExtractor._post_process complexity with characterization tests

- **ID**: ticket-029
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`RegexEntityExtractor._post_process` (radon CC 38, limit 15) is split into
per-domain post-processing helpers for SQL, shell, Docker and Kubernetes, plus
shell path and size normalization helpers. Characterization tests pin the
existing behaviour first: SQL filters/ordering/aggregations/grouping, shell
home-path resolution, size normalization, globs, Docker quoting, Kubernetes
resource aliases, unknown domains and input-copy semantics.

## Acceptance criteria

- [x] AC-01: `_post_process` is below complexity 15, the characterization tests pass before and after the change, and the extraction/post-processing unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_post_process` 38 → 2; helpers `_post_process_shell` 13,
`_normalize_shell_size` 7, `_post_process_sql` 6, `_normalized_shell_path` 5,
`_normalize_shell_result_path` 4, `_post_process_docker` 3,
`_post_process_kubernetes` 2, `_apply_sql_aggregation` 1 and
`_is_user_folder_text` 1. The 38 new characterization tests pass on the
previous and refactored implementation; the new test file plus
`tests/iterative/test_postprocessing.py`, `test_extraction.py`,
`test_custom_patterns.py` and `test_semantic_entities.py` pass, 76 tests.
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
