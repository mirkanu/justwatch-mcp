---
phase: 01-server-tools
plan: 01
subsystem: foundation
tags: [python, fastmcp, venv, config, pytest, fixtures]
dependency_graph:
  requires: []
  provides: [venv, config-module, pytest-harness, test-fixtures]
  affects: [01-02, 01-03]
tech_stack:
  added:
    - fastmcp==3.4.2
    - simple-justwatch-python-api==1.3.1
    - uvicorn==0.49.0
    - python-dotenv==1.1.1
    - pytest==8.3.4
  patterns:
    - env-var config loading via os.environ.get with defaults
    - SimpleNamespace mocks for NamedTuple test data
    - TDD (RED/GREEN) for config module
key_files:
  created:
    - requirements.txt
    - .env.example
    - config.py
    - pytest.ini
    - tests/conftest.py
    - tests/test_config.py
  modified: []
decisions:
  - "python-dotenv pinned to 1.1.1 (not 1.0.1) — fastmcp 3.4.2 requires >=1.1.0"
  - "pytest.ini adds pythonpath=. so tests/test_config.py can import config from project root"
metrics:
  duration: 443s
  completed: "2026-06-06"
  tasks_completed: 3
  files_created: 6
---

# Phase 1 Plan 1: Foundation (venv, config, pytest scaffold) Summary

Python virtualenv established with all pinned dependencies; config.py exports REGION and SUBSCRIPTIONS from env vars with hardcoded UK defaults; pytest discovers tests/ and all 5 config tests pass; shared fixtures provide mock JustWatch data objects for downstream plans.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create virtualenv and pin dependencies | 32bcf02 | requirements.txt, .env.example |
| 2 (RED) | Config tests — RED phase | 1b248a6 | tests/test_config.py |
| 2 (GREEN) | Implement config.py — GREEN phase | 441df6e | config.py |
| 3 | Create pytest config and shared fixtures | 781660a | pytest.ini, tests/conftest.py |

## config.py Public Interface

Plans 02 and 03 import from `config.py`:

```python
from config import REGION, SUBSCRIPTIONS, load_subscriptions

REGION: str          # "GB" by default (env: JUSTWATCH_REGION)
SUBSCRIPTIONS: set[str]  # {"nfx","dnp","amp","atp","bbc","itv","al4"} by default (env: SUBSCRIPTIONS)

def load_subscriptions() -> set[str]: ...  # re-reads env at call time
```

## Fixture Names Available to Plan 02

From `tests/conftest.py`:

| Fixture | Type | Description |
|---------|------|-------------|
| `make_offer` | factory fn | `(short_name, name, monetization="FLATRATE") -> SimpleNamespace` |
| `make_entry` | factory fn | `(title, object_type, offers) -> SimpleNamespace` |
| `sample_results` | list | 3 entries: Stranger Things (Netflix+Hayu), EastEnders (BBC ADS), Some Paramount Show (Paramount+) |

SimpleNamespace shape matches `simplejustwatchapi` NamedTuples: `.title`, `.object_type`, `.offers[n].monetization_type`, `.offers[n].package.name`, `.offers[n].package.short_name`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] python-dotenv version incompatibility**
- **Found during:** Task 1 pip install
- **Issue:** Plan specified `python-dotenv==1.0.1` but fastmcp 3.4.2 requires `python-dotenv>=1.1.0`
- **Fix:** Updated pin to `python-dotenv==1.1.1` (latest in 1.1.x series, same minor)
- **Files modified:** requirements.txt
- **Commit:** 32bcf02

**2. [Rule 3 - Blocking] pytest couldn't import config module from tests/subdirectory**
- **Found during:** Task 2 (GREEN phase test run)
- **Issue:** pytest running from project root couldn't find `config` module when tests are in `tests/` subdirectory
- **Fix:** Added `pythonpath = .` to `pytest.ini` (pytest 7+ feature). Created pytest.ini early (planned for Task 3) to unblock Task 2 tests.
- **Files modified:** pytest.ini
- **Commit:** Part of 781660a (pytest.ini committed with Task 3)

## Actual Installed Versions

| Package | Planned | Actual | Note |
|---------|---------|--------|------|
| fastmcp | 3.4.2 | 3.4.2 | As planned |
| simple-justwatch-python-api | 1.3.1 | 1.3.1 | As planned |
| uvicorn | 0.49.0 | 0.49.0 | As planned |
| python-dotenv | 1.0.1 | 1.1.1 | Bumped — fastmcp requires >=1.1.0 |
| pytest | 8.3.4 | 8.3.4 | As planned |

## TDD Gate Compliance

- RED commit: `1b248a6` — test(01-01): add failing tests for config env-var loading
- GREEN commit: `441df6e` — feat(01-01): implement config.py with env-driven SUBSCRIPTIONS and REGION
- REFACTOR: Not needed — implementation was clean

## Self-Check: PASSED

- `requirements.txt` exists: FOUND
- `.env.example` exists: FOUND
- `config.py` exists: FOUND
- `pytest.ini` exists: FOUND
- `tests/conftest.py` exists: FOUND
- `tests/test_config.py` exists: FOUND
- RED commit 1b248a6: FOUND
- GREEN commit 441df6e: FOUND
- All 5 tests passing: CONFIRMED
