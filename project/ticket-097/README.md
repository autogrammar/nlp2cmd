# Ticket 097: Split saving to a file and repair copying to the clipboard (PLF-145)

- **ID**: ticket-097
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-164: after `copy_to_clipboard` nlp2cmd waited 3 seconds and treated a
successful copy as failed. `xclip` stays in the background to serve the clipboard and
keeps its error stream open, and nlp2cmd waited for the end of that stream. The new
`nlp2cmd.utils.clipboard.copy_to_clipboard` waits for the program only.

Planfile PLF-145: `_legacy_multi_save_to_file` had a cyclomatic complexity of 55. It is
split into small functions; the content of the saved file does not change.

## Acceptance criteria

- [x] AC-01: Copying with xclip returns at once and is reported as copied; the saved file is the same as before.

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

- 19 tests: 18 pass on both versions, the one for the background program fails on the
  old code.
- With the real `xclip` on a virtual display, the copy takes 0.01 s instead of 3 s.
- Both versions gave the same lines and messages for 200,000 random sets of records.
  Each of 3 errors inserted on purpose was detected.
- The full suite passes (3390 tests).
