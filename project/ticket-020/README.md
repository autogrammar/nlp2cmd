# Ticket 020: Fix nlp2cmd wheel setup providers and version

- **ID**: ticket-020
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-16

## Goal and scope

PLF-107 application slice. Use the actual installed distribution version for the CLI and package the browser-cache and desktop setup providers. The integration workstream connects the existing console script names in the subsequent metadata change.

## Acceptance criteria

- [x] AC-01: The installed CLI and source checkout report version 1.1.28 from their metadata without adding work to ordinary startup.
- [x] AC-02: Both setup providers and the desktop installer are present in the wheel and can be verified without installing host packages.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Assessment unavailable: managed ticket storage bridge declined the radar assessment.
Advisory only; no execution or merge approval.
<!-- ticket-radar:end -->

## Verification

Thirteen existing entry-point tests passed. The source checkout and the
installed wheel report 1.1.28. A fresh import leaves version resolution
unloaded until requested. Installed package resources exercised apt, dnf,
pacman and the browser-cache setup with mocked effects. The desktop provider
handles help, invalid arguments and repeated installation.
