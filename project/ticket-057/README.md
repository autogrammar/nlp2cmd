# Ticket 057: Type only the requested text in browser plans (PLF-141)

- **ID**: ticket-057
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-141. Browser plans typed more than the user asked for:

- `wpisz w pole: abc, naciśnij enter` typed `abc, naciśnij enter` and then
  also pressed Enter. The text was cut only before `oraz`, `and` or `i`
  followed by the Enter instruction.
- `type "report.pdf"` typed the quotes as well.
- `type: hello` gave no typing step, because the patterns need a space after
  the verb.

The typed text now ends at the next instruction (press Enter, submit, save or
copy) after a comma or conjunction. Words such as `send` or `wyślij` also
occur in normal text, so they count as an instruction only when they end the
clause or are followed by the form. Text in quotes is kept whole.

## Acceptance criteria

- [x] AC-01: Following instructions and enclosing quotes are not typed,
  `type:` works, and commas and conjunctions in the text are kept.

## Known limit

Unquoted text that ends with such a verb, for example `type wait and send`,
is read as an instruction. Quotes avoid this: `type "wait and send"`.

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

## Verification

- `tests/unit/test_browser_type_text.py` has 17 tests. 11 fail on the previous
  code; the other 6 check that ordinary text is kept and pass on both.
- In the 20,487 prompts compared in ticket-053, only prompts with the typing
  phrase changed. All of them now type `nlp2cmd`, and the other actions, plan
  ids and params are the same.
