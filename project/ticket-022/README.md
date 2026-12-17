# Ticket 022: Report Python build provenance for nlp2cmd CLI

- **ID**: ticket-022
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

PLF-110. Implement Wellmanifest PYTHON-DIST-002 for the nlp2cmd wheel's console entry points.

## Acceptance criteria

- [x] AC-01: Report source, installation and wheel facts, including missing and stale evidence. Version lookups have no installer or server side effects.
- [x] AC-02: All five installed commands report the facts and Wellman clears their version introspection findings.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Assessment unavailable: managed ticket storage bridge declined the radar assessment.
Advisory only; no execution or merge approval.
<!-- ticket-radar:end -->

## Verification

The source regression run passed 23 tests and skipped four optional MCP
tests. All five console scripts from the installed wheel displayed the
version facts and exited with stdin open. The built wheel matched the
Python source byte-for-byte. The regression test detected a stale module
with the same version and byte length. Wellman reported zero errors and
one pre-existing scanner compatibility warning.
