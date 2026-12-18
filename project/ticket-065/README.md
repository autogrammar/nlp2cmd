# Ticket 065: Separate browser instructions from addresses and data (PLF-142)

- **ID**: ticket-065
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-142 / #91 follow-up. Recognize search-only form requests in Polish and English. Apply the approved extension to all plans and keep addresses, output filenames and quoted arguments from requesting browser actions. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No live browsing, release, protected changes or configuration edits.

## Acceptance criteria

- [x] AC-01: Verify spaced and mixed-case searches on roots and deep links. Test action words in the host, path, query and fragment. Search alone must never type, fill or submit.
- [x] AC-02: Check explicit fill, typing, submission, content and output actions. Verify that URL text, filenames and quoted values cannot trigger actions in any browser plan. Run browser regression tests and evaluate 23,047 synthetic plans.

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
