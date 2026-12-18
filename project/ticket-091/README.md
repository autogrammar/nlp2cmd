# Ticket 091: Record the published 1.1.29 release in the maintenance summary (PLF-146)

- **ID**: ticket-091
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Update the indexed maintenance summary. It still said 1.1.29 was waiting for a
release, but the version is on PyPI.

This ticket replaces ticket-087, which the owner approved taking over on
2026-12-18. Its change added `data/patterns.json` to the source archive. It is
dropped, because the published archive cannot change and the owner decided to
remove that file. The patch is kept in
`.subactor/recovery/ticket-087-handoff-20261218/`.

## Acceptance criteria

- [x] AC-01: The summary states the release and the SHA-256 of both PyPI files.
- [x] AC-02: The summary names the test that fails in the source archive, and why.
- [x] AC-03: The next steps no longer ask for a release.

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
| Estimated effort | 47 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
