# Ticket 025: Declare read-only MCP tool annotations for ApiFit compatibility

- **ID**: ticket-025
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

All five nlp2cmd MCP tools (`nlp2cmd_analyze`, `nlp2cmd_plan`,
`nlp2cmd_resolve_uri`, `nlp2cmd_uri_plan`, `nlp2cmd_list_system_uris`) are
analysis and planning operations. They did not declare MCP
`annotations.readOnlyHint`, so ApiFit rejected them with `read_only_required`
when fitting a request over `via="mcp"`. The tools now declare
`annotations {readOnlyHint: true, destructiveHint: false}` so ApiFit can match
them under its read-only contract.

## Acceptance criteria

- [x] AC-01: every MCP tool declares `annotations.readOnlyHint: true` and `destructiveHint: false`, and the ApiFit `fit(..., via="mcp")` contract test passes when apifit is installed.

## Verification

`tests/unit/test_mcp_server.py` asserts the read-only annotations on all five
tools and, when `apifit` is importable, verifies that
`apifit.fit(..., via="mcp")` returns an `executed: false` JSON-RPC `tools/call`
plan and rejects undeclared fields. `./project/governance-check.sh` passes. No
handler behaviour or runtime dependency changes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
