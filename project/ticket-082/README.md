# Ticket 082: Add the missing command patterns to the package (PLF-154)

- **ID**: ticket-082
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-154. `data/` and `src/nlp2cmd/data/` hold different versions of
the command patterns. In the repository both are read, but an installed package
has only its own copy. There, "działające procesy" was not recognized.

The packaged copy now has the 133 missing keywords, and "df -h" gets its path.
A test fails if a keyword is added only to `data/`.

## Acceptance criteria

- [x] AC-01: The same request gives the same command inside and outside the repository.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | L |
| Estimated effort | 62 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 1,455 phrases give the same command inside and outside the repository. Before
  the change, 24 of them differed. Results inside the repository are unchanged.
- `tests/unit/test_packaged_patterns.py` has 4 tests. 3 of them fail on the
  previous files and all pass now.
- The full suite passes (3294 tests).
