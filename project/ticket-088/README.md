# Ticket 088: Delete the enhanced context module (PLF-153)

- **ID**: ticket-088
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-153, part 2, after #142. The module read its patterns from a fixed
path on one computer. In an installed package it therefore found no match for any
of four test requests. Nothing in the package uses it now.

Two test files depended on it and are rewritten instead of deleted, because the
validator rejects a pull request that deletes test files.
`test_enhanced_context.py` is now a removal guard for the module and its
pipeline switch. `test_typo_tolerance.py` only printed results and had no
assertion; it now asserts the typo corrections that remain in
`nlp2cmd.nlp.normalizer` and in the rule-based pipeline.

## Acceptance criteria

- [x] AC-01: No code in src or tests imports the enhanced context.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- The full suite passes (3356 tests).
- `git grep enhanced_context` finds no import in `src`; the only reference in
  `tests` is the removal guard in `tests/unit/test_enhanced_context.py`.
