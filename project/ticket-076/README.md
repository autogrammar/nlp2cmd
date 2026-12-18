# Ticket 076: Use saved passwords only on their own website (PLF-159)

- **ID**: ticket-076
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-159. Saved passwords were matched by parts of strings. A password
for `github.com` matched `evil-github.com`, one for `x.com` matched
`fedex.com`, and an entry without an address matched every website.
`GITHUB_PASSWORD` was also used for `github.example.net`. The KeePassXC and
Bitwarden searches returned entries that only mention the website in a note,
and the first one was used.

A host name now matches itself, its subdomains and its parent domains. A name
without a dot, such as `github`, matches the main part of a host name. The
login step also checks the address of the open page before it types.

Users may notice two changes. Entries without an address are no longer used,
and an environment variable must be named after the main part of the address
(`EXAMPLE_PASSWORD` for `mail.example.com`, not `MAIL_PASSWORD`).

## Acceptance criteria

- [x] AC-01: A password is never typed on a website with a similar or unrelated address.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 63 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_credential_matching.py` has 26 tests. 15 of them fail on the
  previous code and all pass now.
- The full suite passes (3193 tests).
