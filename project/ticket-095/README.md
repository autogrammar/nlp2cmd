# Ticket 095: Complete the 1.1.30 changelog (PLF-162)

- **ID**: ticket-095
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-162. The changelog for 1.1.30 describes the changes merged after
1.1.29 and has a release date: the enhanced context removal (#142, #143, #145)
and the removal of the duplicate pattern and template files (#147). The lint
settings in #148 are not user-visible.

## Acceptance criteria

- [x] AC-01: Each user-visible change since 1.1.29 has an entry, and the release date is set.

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
| Estimated effort | 40 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- Each entry was compared with the description of its pull request.
- `bash project/governance-check.sh` passes.
