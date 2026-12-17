# Ticket 047: Restore urllib imports broken by the browser multi-action mixin split

- **ID**: ticket-047
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Fix Planfile PLF-136. Refactor c3d09f7, which split
`pipeline_runner_browser_multi` into mixins, mechanically rewrote `url` to
`state.url`. That also turned six `from urllib.parse import ...` lines into
`from state.urllib.parse import ...`, and no `state` module exists.

- In `_legacy_multi_extract_companies`, the local
  `from state.urllib.parse import parse_qs, unquote, urlparse` made `urlparse`
  a local name for the whole function (ruff F823). Every earlier `urlparse()`
  call raised `UnboundLocalError`. `except` blocks hid it, which disabled the
  Oferteo homepage jump.
- Relative company and profile links reached `from state.urllib.parse import
  urljoin` and raised `ModuleNotFoundError`. The same happened for the direct
  contact-URL probe in `_forms`.

This change restores `urllib.parse` in all six imports. It also drops the
local `urlparse` import, because the module already imports it at the top.

## Acceptance criteria

- [x] AC-01: Both mixins import only resolvable modules, and `urlparse` is not local in `_legacy_multi_extract_companies`.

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

There are 3 new tests in `tests/unit/test_browser_multi_urllib_imports.py`.
All 3 fail on the previous code and pass with the fix. The full default test
suite passes: 2828 passed, 1 skipped. ruff F821, F823 and F811 are clean for
both mixins.
