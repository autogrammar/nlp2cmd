# Ticket 106: Give each form field only its own value (PLF-178)

- **ID**: ticket-106
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-19

## Goal and scope

Planfile PLF-178. The search for a value compared parts of words in both directions, so a
field could get the value of another one. Since #178 fills forms again, such a form could
also be sent.

| Field | Before | Now |
|---|---|---|
| company with the id "c", no value | the message ("wiadomosc" contains "c") | empty |
| "Nazwa firmy", "Company name" | name of the person | company |
| "Last name" | first name | last name |
| "Adres strony WWW" | postal address | website |
| "username" | name of the person | empty |

Words are now compared as a whole, with Polish endings. All descriptions of the field are
read, and the most exact match wins. A known field without a value stays empty. A value from
`data/form_data.json` is also used for the other names of the same field.

## Acceptance criteria

- [x] AC-01: No field receives the value of another field, and a known field without a value stays empty.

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
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- 29 new tests; 10 of them fail on the old code.
- Real browser, local page: the company field is sent empty instead of with the message.
- The full suite passes with nlp2cmd-intent 0.1.3.
