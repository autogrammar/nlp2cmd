# Ticket 074: Preserve quoted browser text and separate follow-up actions (PLF-142)

- **ID**: ticket-074
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-142 / #91. Fix the additional cases found after PR #119. Preserve quoted type arguments with nested quotation marks, distinguish a trailing instruction from data and verify the resulting action sequence without a browser. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No real browser, submission, external site, publication to a package registry or release.

## Acceptance criteria

- [x] AC-01: Reproduce unrequested actions in quoted data and text corruption with explicit, negated and neutral suffixes. Ensure that quoted actions do not request typing, filling, pressing Enter or submitting a form.
- [x] AC-02: Preserve explicit operations after the closing quote and the literal text to be entered. Exercise both languages, run the browser tests and compare the baseline of 23,047 plans and 5,688 additional probes on both Python versions.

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
