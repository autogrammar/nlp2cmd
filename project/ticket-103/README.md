# Ticket 103: Describe the 1.1.30 repairs and require nlp2cmd-intent 0.1.3 (PLF-162)

- **ID**: ticket-103
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-19

## Goal and scope

Planfile PLF-162. After the changelog of 1.1.30 was written, #158, #159, #160, #163, #168 and
#170 were merged, and nlp2cmd-intent 0.1.3 was published. The changelog now describes
their effects, and nlp2cmd requires 0.1.3, because older versions select the opposite
command for some requests.

## Acceptance criteria

- [x] AC-01: Each user-visible change since 1.1.29 is described, and an installation gets nlp2cmd-intent 0.1.3 or newer.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 40/100 |
| Complexity | M |
| Estimated effort | 43 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- Each entry was compared with the merged pull request.
- nlp2cmd-intent 0.1.3 is on PyPI; the wheel of this branch installs it on Python 3.11 and 3.12.
