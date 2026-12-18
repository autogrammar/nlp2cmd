# Ticket 054: Adopt the wellmanifest/docs standard in nlp2cmd

- **ID**: ticket-054
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

nlp2cmd had no `.governance/docs.json`, so the `wellmanifest/docs` checker
refused every new report in this repository. This ticket adds the pin to the
published revision `68b1dedf` and its policy digest.

The standard also requires a link from README to the documentation index.
While adding it, 15 of the 23 relative links in README turned out to be
broken, because the documents had been moved or deleted:

- 11 links now point to the new location under `docs/`.
- The `nlp2dsl` link pointed outside this repository. It is now a GitHub URL.
- `PROJECT_STRUCTURE.md` was deleted on 2026-03-16. Its row is replaced by
  the link to `docs/README.md`.
- The Cache Management and Evolutionary Cache documents were deleted on the
  same day and have no successor, so their rows are removed.

## Acceptance criteria

- [x] AC-01: The docs checker passes on this change, and README has no broken
  relative links.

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

## Verification

- The docs checker at the pinned revision returns `ok: true` with no findings
  when it gets the inventory of managed copies from
  `.governance/manifest.lock.json` through `--managed-copies`.
- Without that option it reports
  `.governance/docs/information/continuity-namespaces.md`: the managed
  `.governance/managed-copies.json` from new-project 0.20.160 does not list
  this file. new-project 0.20.176 does, so the upgrade in PLF-116 removes the
  need for the option.
