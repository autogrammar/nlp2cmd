# Ticket 090: Remove the enhanced context from the documentation (PLF-153)

- **ID**: ticket-090
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-153, part 3. `docs/architecture/web-automation.md` described the
enhanced context detector, which is removed. The section on performance
is removed as well, because all its examples used the detector.

## Acceptance criteria

- [x] AC-01: The document has no reference to the removed module.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- A search finds no reference to the detector in the document.
- The remaining code blocks and headings are complete.
