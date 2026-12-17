# Ticket 031: Reduce TemplateGenerator._prepare_sql_entities complexity with characterization tests

- **ID**: ticket-031
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`TemplateGenerator._prepare_sql_entities` (radon CC 34, limit 15) is split into
focused helpers for column normalization, filters/ordering alias promotion,
WHERE/ORDER/LIMIT clause building and SELECT aggregation. Characterization
tests pin the existing behaviour first: column variants, input-copy semantics,
alias precedence, list/dict/string WHERE and ORDER forms, LIMIT validation,
aggregation mapping and non-select intents.

## Acceptance criteria

- [x] AC-01: `_prepare_sql_entities` is below complexity 15, the characterization tests pass before and after the change, and the SQL template unit/iterative selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_prepare_sql_entities` 34 → 3; helpers `_build_sql_where` 11,
`_build_sql_order` 8, `_apply_sql_entity_aliases` 5, `_build_sql_limit` 4,
`_normalize_sql_columns` 3, `_format_sql_filter` 2,
`_format_sql_assignment` 2, `_format_sql_order_item` 2 and
`_apply_sql_select_aggregation` 2. The 15 new characterization tests (35 cases)
pass on the previous and refactored implementation; the template selection
passes, 73 tests. `./project/governance-check.sh` passes.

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
