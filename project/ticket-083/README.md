# Ticket 083: Reject commands without a required value (PLF-158)

- **ID**: ticket-083
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-158, part 2, after #135. The pipeline reported success for
commands that cannot work: `rm` without a file, `docker build -t {tag}`,
`kill -9 PID`, `docker stop`. Of 658 successful commands in a sample of 1,455
phrases, 238 were incomplete. They now fail with a message such as
`Missing for remove: target`, which the user sees in run mode.

Scaling without a number also fails now. Before, it silently used 1 replica.
"docker uruchom nginx" and "docker run -p 8080:80 nginx" keep their image.

## Acceptance criteria

- [x] AC-01: No command with a missing required value is reported as a success.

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

- The same 1,455 phrases were run before and after both parts. Every command that
  changed to a failure was incomplete.
- `tests/iterative` has 38 new test cases. Six older requests expected success
  without a table, name, image or container. The request or the expected command
  now includes it.
- The full suite passes (3359 tests).
