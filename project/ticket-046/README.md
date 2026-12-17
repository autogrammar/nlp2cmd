# Ticket 046: refactor(web_schema): split SiteExplorer _analyze_page heuristics (PLF-128)

- **ID**: ticket-046
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-17

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-128. Split the legacy
`SiteExplorerPageMixin._analyze_page` (radon CC 40) into focused helpers for
title/forms loading, field classification (junk/contact), iframe forms, same-domain
link extraction and link deduplication while preserving scoring/extraction results.

## Acceptance criteria

- [x] AC-01: `_analyze_page` delegates DOM/HTML heuristics to focused helpers with unchanged field counts, iframe synthesis and link filtering.
- [x] AC-02: Characterization tests cover form fields, junk/contact scoring categories, iframe fallback, and same-domain/dedup link extraction.
- [x] AC-03: New tests and `project/governance-check.sh` pass; only the page mixin and its tests change.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
