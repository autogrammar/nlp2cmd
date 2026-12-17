# Ticket 049: Restore shadowed shell entity patterns for file and process_name

- **ID**: ticket-049
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Fix Planfile PLF-138 (ruff F601). `RegexEntityExtractor.SHELL_PATTERNS` in
`src/nlp2cmd/generation/regex.py` defined two keys twice, and Python keeps
only the last value:

- `'file'`: the path and extension patterns added on 2026-01-24 (4ffcc22)
  were shadowed by the delete-file pattern added on 2026-01-26 (b3afee7).
  As a result, `./app/server.log` was extracted as `.`.
- `'process_name'`: the process-search patterns added in b3afee7 (`find
  process X`, `ps aux | grep X`) were themselves shadowed by the older
  2026-01-22 entry lower in the dict.

The history shows that both commits meant to add patterns, not to replace
them. Extraction takes the first match per entity, so this change merges
each key into one list:

- The previously effective patterns come first, so every previous match is
  unchanged.
- The shadowed patterns follow as fallbacks.
- The key keeps its first position, so the dict order does not change.

## Acceptance criteria

- [x] AC-01: No duplicate keys remain. Previous matches are unchanged, and the shadowed patterns apply as fallbacks.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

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

## Verification

- There are 7 new tests in `tests/unit/test_regex_shell_duplicate_keys.py`.
  - 4 fail on the previous code: the duplicate-key check, the two path
    extractions and `ps aux | grep nginx`.
  - 3 characterization tests pass on both versions.
- A comparison with the previous module showed:
  - The key order is identical.
  - Every previous list is a prefix of the new one.
  - Only queries that previously had no regex match change.
- The full default suite passes: 2835 passed, 1 skipped.
- The existing regex suites give the same result with the patterns merged
  in either order (108 tests).
