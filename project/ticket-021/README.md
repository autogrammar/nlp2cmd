# Ticket 021: Connect nlp2cmd wheel setup entry points

- **ID**: ticket-021
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-16

## Goal and scope

PLF-107 integration slice. Connect both existing setup executable names to the wheel-contained providers introduced in ticket-020.

## Acceptance criteria

- [x] AC-01: A freshly installed wheel resolves and runs both existing setup executables. Verify their help and exercise the browser cache and Linux package paths with mocked effects.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Assessment unavailable: managed ticket storage bridge declined the radar assessment.
Advisory only; no execution or merge approval.
<!-- ticket-radar:end -->

## Verification

A freshly installed wheel reports version 1.1.28. Both console scripts
display help. The browser-cache and desktop tests exercised the providers
with mocked Playwright, apt, dnf and pacman effects. The 13 existing CLI
entry-point tests passed. Wellman reports zero errors.
