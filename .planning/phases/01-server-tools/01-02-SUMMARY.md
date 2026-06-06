---
phase: 01-server-tools
plan: 02
subsystem: tools
tags: [python, justwatch, filtering, tdd, subscription-filter]
dependency_graph:
  requires: [01-01]
  provides: [search_content, check_title, tools-module]
  affects: [01-03]
tech_stack:
  added: []
  patterns:
    - secondary client-side subscription filter on offer.package.short_name
    - dict.fromkeys deduplication preserving insertion order
    - monkeypatch.setattr for mocking module-level imports in pytest
    - TDD RED/GREEN cycle for pure function logic
key_files:
  created:
    - tools.py
    - tests/test_tools.py
  modified: []
decisions:
  - "Filter on short_name only — no monetization_type == FLATRATE gate — free ADS services (BBC iPlayer, ITVX, Channel 4) must not be excluded"
  - "Secondary client-side filter required even though providers list is passed to JustWatch — API can still return non-subscribed offers on matched titles (research Pitfall 5)"
  - "jw_search imported at module level as alias so tests can monkeypatch tools.jw_search"
  - "autouse fixture sets config.SUBSCRIPTIONS in all tool tests to prevent env bleed"
metrics:
  duration: 299s
  completed: "2026-06-06"
  tasks_completed: 2
  files_created: 2
---

# Phase 1 Plan 2: search_content and check_title with subscription filtering Summary

Two pure JustWatch query functions implemented with TDD: search_content filters streaming results to subscribed services only (ADS/free services included), and check_title returns case-insensitive availability with the list of matching subscribed services.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 (RED) | Write failing behavior tests for both tools | ca732c6 | tests/test_tools.py |
| 2 (GREEN) | Implement tools.py to pass all tests | bf7a75d | tools.py |

## Public Interface (tools.py)

Plan 03 imports from `tools.py`:

```python
from tools import search_content, check_title

def search_content(query: str, content_type: str | None = None) -> list[dict]:
    """Returns list of dicts, each: {"title": str, "type": str, "services": list[str]}
    Only entries available on at least one subscribed service are included.
    type is lowercase: "movie" or "show".
    content_type="movie" -> object_types=["MOVIE"], "show" -> ["SHOW"], None -> both.
    """

def check_title(title: str) -> dict:
    """Returns {"available": bool, "title": str, "services": list[str]}
    Case-insensitive match against entry.title.
    If not found or not on any subscribed service: available=False, services=[].
    """
```

## Filtering Behavior (Confirmed by Tests)

| Scenario | Result |
|----------|--------|
| Stranger Things (Netflix + Hayu) — hayu not subscribed | services=["Netflix"] only |
| EastEnders (BBC iPlayer, ADS monetization) — bbc subscribed | services=["BBC iPlayer"] — ADS not excluded |
| Some Paramount Show (Paramount Plus only) — pmp not subscribed | dropped entirely from output |
| Duplicate offers for same service | deduplicated via dict.fromkeys |

## Deviations from Plan

None — plan executed exactly as written. The test structure, filtering logic, and implementation all matched the plan's specification.

## TDD Gate Compliance

- RED commit: `ca732c6` — test(01-02): add failing tool tests
- GREEN commit: `bf7a75d` — feat(01-02): implement search_content and check_title
- REFACTOR: Not needed — implementation was clean and matched plan spec

## Self-Check: PASSED

- `tools.py` exists: FOUND
- `tests/test_tools.py` exists: FOUND
- `tools.py` contains `def search_content(`: FOUND
- `tools.py` contains `def check_title(`: FOUND
- `tools.py` contains `from simplejustwatchapi.justwatch import search as jw_search`: FOUND
- `tools.py` contains `short_name in config.SUBSCRIPTIONS`: FOUND
- `tools.py` does NOT contain `== "FLATRATE"`: CONFIRMED
- `tests/test_tools.py` contains 5 test functions: CONFIRMED
- RED commit ca732c6: FOUND
- GREEN commit bf7a75d: FOUND
- All 10 tests passing (5 config + 5 tool): CONFIRMED
