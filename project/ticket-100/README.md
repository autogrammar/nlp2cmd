# Ticket 100: Ask for a missing condition or service instead of guessing (PLF-167, PLF-168)

- **ID**: ticket-100
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-167: "usuń rekord 5 z tabeli users" gave `DELETE FROM users;`, which deletes
every record. Without a recognized condition the result is now "Missing for delete: where".
A request to empty a table gives `TRUNCATE TABLE` when the detector recognizes it.

Planfile PLF-168: "zatrzymaj usługę" gave `systemctl stop nginx`, because a missing service
was filled with nginx. The name is now reported as missing unless the user sets
`NLP2CMD_DEFAULT_SERVICE`. The name in "restart redis" or "uruchom ponownie redis" is
recognized, and a name may contain a dot.

## Acceptance criteria

- [x] AC-01: No DELETE without a condition and no command for a service that the request does not name.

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
| Estimated effort | 54 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 22 new tests.
- 1,455 reference queries: 9 results differ, none became worse. The only command that
  disappeared is `DELETE FROM users;`.
- The full suite passes.
