# Ticket 078: Include source test inputs and verify nlp2cmd 1.1.29 (PLF-146)

- **ID**: ticket-078
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

PLF-146 / #95. Verify the 1.1.29 distribution without publishing it. Supply the reference schema and the versioned example initializer to source-archive tests. Update the existing repository maintenance summary with the fixes, evidence and unresolved work. SESSION_EXECUTION_AUTHORIZATION covers the requested maintenance work, local checks and a public PR for independent review. No release tag, registry upload, cleanup, protected configuration or ownership changes.

## Acceptance criteria

- [x] AC-01: Check the narrow integration ownership and confirm that PLF-108 remains separate. Verify VERSION, project version and the local distribution entry in uv.lock without changing the dependency resolution.
- [x] AC-02: Build the source and wheel distributions, verify package contents and run the installed wheel and CLI checks in fresh Python 3.11 and 3.12 environments. Compare plan fingerprints and exercise the source archive tests.
- [x] AC-03: Update the canonical maintenance summary in Polish with PLF-147 through PLF-151, linked changes, test results and outstanding decisions. Validate the documentation, index and governance.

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
