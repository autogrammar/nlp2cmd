# Ticket 053: Split BrowserAdapter.generate into intent and action builders (PLF-129)

- **ID**: ticket-053
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-129. `BrowserAdapter.generate` in
`src/nlp2cmd/adapters/browser.py` had radon CC 40 (limit 15).

The method now finds the URL, detects the intents and calls one helper per
action group:

- `_BrowserIntents` holds the detected intents.
- `_PlanDraft` collects the actions, params, plan id and explanation.
- `_add_exploration`, `_add_company_extraction`, `_add_interaction`,
  `_add_article_extraction` and `_add_save` add the actions.

The generated plans are unchanged. The stderr trace printed with
`NLP2CMD_DEBUG=1` is different: it prints the intents as one record and no
longer prints a line for each chosen path.

## Acceptance criteria

- [x] AC-01: Characterization tests pin the generated plans. They are
  unchanged, and `generate` drops to CC 8.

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

- `tests/unit/test_browser_adapter_generate.py` has 15 tests. They pass on
  the code before and after the refactor.
- The complete result of `generate` was compared before and after for
  20,487 prompts: every combination of 12 phrases over 5 base commands,
  plus 7 entity and confidence cases. The results are identical and cover
  176 distinct plan ids.
- radon: `generate` dropped from E (40) to B (8). The largest helper is
  `_add_exploration` at B (9).
