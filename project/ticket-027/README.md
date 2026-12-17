# Ticket 027: Reduce _extract_entities complexity with characterization tests (STARTER-006)

- **ID**: ticket-027
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

`EnhancedContextDetector._extract_entities` (radon CC 22, limit 15) is split
into language, NLTK, TextBlob and regex helpers on the same class. The optional
backends and their failure handling are pinned by characterization tests first;
the public method delegates and returns the same dictionary.

## Acceptance criteria

- [x] AC-01: `_extract_entities` is at or below complexity 15, the characterization tests pass before and after the change, and the wider regex/enhanced/generation unit selection passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

## Verification

radon: `_extract_entities` 22 → 1; helpers `_extract_nltk_entities` 8,
`_extract_user_entity` 6, `_extract_regex_entities` 6,
`_extract_language_entity` 3 and `_extract_textblob_entities` 3. The 10 new
characterization tests pass on the previous and refactored implementation; the
wider unit selection `-k "regex or enhanced or generation"` passes, 34 tests.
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
