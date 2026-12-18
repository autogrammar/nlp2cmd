# Ticket 064: Call local LLMs with the declared HTTP client (PLF-152)

- **ID**: ticket-064
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Planfile PLF-152. Five modules imported `requests`, which `pyproject.toml` does
not declare. In a clean install:

- the evolutionary cache was off, because `generation/pipeline.py` hides the
  ImportError;
- the action, shape and canvas planners skipped their local LLM call;
- `nlp2cmd doctor` could not check the Ollama models.

All five now use `httpx`, which is a declared dependency.

## Acceptance criteria

- [x] AC-01: The calls work when `requests` cannot be imported, and no module in
  `src` imports it.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 63 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

## Verification

- `tests/unit/test_llm_calls_without_requests.py` has 8 tests that call a local
  stand-in for Ollama. 5 of them fail on the previous code.
- The full suite gave 2934 passed and 1 failed. The failure,
  `test_bulk_detection_throughput`, measures speed and ran with a load average
  of about 60; it passed in 3 of 3 separate runs.
