# Ticket 019: Defer expensive imports from nlp2cmd CLI discovery

- **ID**: ticket-019
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-16

## Goal and scope

Reduce time spent importing nlp2cmd when discovering its CLI while preserving public exports and dispatch.

## Acceptance criteria

- [x] AC-01: Installed help output matches the baseline. Existing CLI tests and the compatibility probe pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Assessment unavailable: managed ticket storage bridge declined the radar assessment.
Advisory only; no execution or merge approval.
<!-- ticket-radar:end -->

## Verification

Thirteen existing entry-point tests passed. The installed wheel preserved
the output of root help, version, doctor help and plan help. The compatibility
probe confirmed that callers can still import the public runner classes.
A ten-pair local wheel comparison measured help at a median of 961 ms
before the change and 455 ms after. UriBus and semcod/bottlenecks measured
all twenty invocations.
