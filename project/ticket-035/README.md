# Ticket 035: Reduce LLMValidator._build_dynamic_hints complexity with characterization tests

- **ID**: ticket-035
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

`LLMValidator._build_dynamic_hints` (radon CC 38, limit 15) is split into
focused hint builders for error indicators, output line counts, query/command
domains, ping, nmap, find/locate, ls, df/du, ps, curl and keyword overlap.
Characterization tests pin the existing hint text, sorting/truncation,
pipeline base extraction, IP counting, domain match/mismatch text, command
signal ordering and six-term overlap limit.

## Acceptance criteria

- [x] AC-01: `_build_dynamic_hints` is below complexity 15, the characterization tests pass before and after the change, and the hint unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_build_dynamic_hints` 38 → 6; helpers `_hint_nmap` 8,
`_hint_keyword_overlap` 6, `_hint_domains` 5, `_build_error_hint` 4,
`_hint_find` 4, `_count_non_empty_lines` 3, `_hint_ping` 3,
`_query_mentions_camera` 3, `_contains_any` 2, `_hint_ls` 2,
`_hint_df_du` 2, `_hint_ps` 2, `_hint_curl` 2 and `_hint_command_types` 1.
The 21 new characterization tests pass on the previous and refactored
implementation. `./project/governance-check.sh` passes.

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
