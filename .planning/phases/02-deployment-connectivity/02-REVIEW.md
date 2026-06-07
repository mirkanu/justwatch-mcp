---
phase: 02-deployment-connectivity
reviewed: 2026-06-07T00:00:00Z
depth: standard
files_reviewed: 8
files_reviewed_list:
  - Dockerfile
  - .dockerignore
  - config.py
  - server.py
  - tools.py
  - tests/test_config.py
  - tests/test_server.py
  - tests/test_tools.py
findings:
  critical: 1
  warning: 4
  info: 2
  total: 7
status: issues_found
---

# Phase 02: Code Review Report

**Reviewed:** 2026-06-07T00:00:00Z
**Depth:** standard
**Files Reviewed:** 8
**Status:** issues_found

## Summary

Eight files were reviewed covering the Dockerfile, Docker ignore rules, configuration module, MCP server, tools layer, and test suite. The implementation is compact and generally well-structured. One critical security issue was found in the Dockerfile: the container binds to `0.0.0.0` at the CMD layer, overriding the `127.0.0.1` fix applied in `server.py`'s `__main__` guard (which is never reached under uvicorn). Four warnings cover a silent error-swallowing pattern in `search_content`, a config-reload test that does not actually assert the reset was effective, a missing `pytest-starlette` / `httpx` dependency in `requirements.txt`, and an inconsistency between the `search_content` error contract and its callers. Two informational items round out the findings.

---

## Critical Issues

### CR-01: Dockerfile CMD binds uvicorn to 0.0.0.0, exposing port directly to the network

**File:** `Dockerfile:12`
**Issue:** The `CMD` instruction runs:
```
uvicorn server:app --host 0.0.0.0 --port 8000
```
This binds uvicorn to all interfaces inside the container. If the container's port 8000 is published to the host (e.g. `ports: "8000:8000"` in docker-compose), the service is reachable on every network interface of the VPS host — not just through Cloudflare Tunnel. WR-02 from the previous phase fixed `server.py`'s `__main__` block to use `127.0.0.1`, but that block is never executed when the service is launched via `uvicorn server:app …` in CMD. The Dockerfile path is the production code path; the `if __name__ == "__main__"` block is irrelevant at runtime.

The CLAUDE.md for this project explicitly states the service must be accessed through Cloudflare Access/Tunnel. Binding to `0.0.0.0` in the production CMD undermines that security model if the Docker port is ever published.

**Fix:** Change the CMD to bind only to localhost inside the container and rely on Docker's internal networking for the reverse proxy/tunnel sidecar:
```dockerfile
CMD ["uvicorn", "server:app", "--host", "127.0.0.1", "--port", "8000"]
```
If the container must be reachable from the Cloudflare tunnel container on the Docker bridge network (not from the host), keep `0.0.0.0` but ensure the port is **not** published to the host in `docker-compose.yml` (use `expose:` instead of `ports:`). Document which approach is intentional.

---

## Warnings

### WR-01: search_content silently returns a poisoned list on API error instead of raising

**File:** `tools.py:46`
**Issue:** When `jw_search` raises `JustWatchHttpError` or `JustWatchApiError`, `search_content` returns:
```python
return [{"error": str(exc)}]
```
This returns a list containing a single error dict rather than a clean error signal. Callers (including the MCP tool in `server.py`) iterate over this list and treat every element as a valid result. The MCP tool's docstring says "Returns a list of {title, type, services}" — the error dict does not match that shape. A Claude tool call that receives `[{"error": "..."}]` when it expected `[{"title": ..., "type": ..., "services": [...]}]` will silently deliver malformed data with no indication of failure.

`check_title` handles this correctly by returning a dedicated error-shaped dict `{"available": False, "title": ..., "services": [], "error": ...}`. The two tools are inconsistent.

**Fix:** Either raise an exception (let FastMCP handle it as a tool error) or match `check_title`'s pattern and return a single dict with a sentinel field:
```python
except (JustWatchHttpError, JustWatchApiError) as exc:
    raise RuntimeError(f"JustWatch API error: {exc}") from exc
```
FastMCP converts unhandled exceptions into MCP error responses, which Claude handles more gracefully than a mystery list element.

### WR-02: config.SUBSCRIPTIONS is module-level state loaded once at import; env changes during tests do not propagate

**File:** `config.py:17`, `tests/test_config.py:15-27`
**Issue:** `SUBSCRIPTIONS: set[str] = load_subscriptions()` is evaluated once when the module is first imported. Tests that call `config.load_subscriptions()` after `monkeypatch.setenv(...)` correctly test the function, but the module-level `config.SUBSCRIPTIONS` object (which `tools.py` reads at call time via `config.SUBSCRIPTIONS`) remains stale for the lifetime of the module.

The `autouse` fixture `reload_config_after` in `test_config.py` reloads config **after** each test (in the teardown phase), but the tests themselves do not reload config **before** running. This means:
- `test_region_default` and `test_region_env` do reload config inside the test body with `importlib.reload(config)`, which is correct.
- `test_subscriptions_default` and `test_subscriptions_env` never reload — they only test `load_subscriptions()` (the function), not `config.SUBSCRIPTIONS` (the cached module-level value). If any upstream code reads `config.SUBSCRIPTIONS` directly, it sees whatever value was cached at first import, not the monkeypatched env value.

The test coverage for the module-level `SUBSCRIPTIONS` constant is therefore incomplete.

**Fix:** Add an explicit assertion on `config.SUBSCRIPTIONS` after reloading:
```python
def test_subscriptions_env(monkeypatch):
    monkeypatch.setenv("SUBSCRIPTIONS", "nfx,dnp")
    importlib.reload(config)
    assert config.SUBSCRIPTIONS == {"nfx", "dnp"}  # module-level constant, not just the function
```

### WR-03: httpx (or starlette test dependency) absent from requirements.txt

**File:** `requirements.txt`, `tests/test_server.py:14`
**Issue:** `test_server.py` imports `from starlette.testclient import TestClient`. `TestClient` requires `httpx` as a transport backend. `httpx` is not listed in `requirements.txt`. The tests pass in the local `.venv` only if `httpx` was installed as a transitive dependency of `fastmcp` or another package. If the Docker image is built and tests are run inside it (e.g. in CI), the `pip install -r requirements.txt` step will not install `httpx` and the import will fail at runtime with `ImportError`.

**Fix:** Add `httpx` to `requirements.txt`:
```
httpx>=0.27
```
Alternatively, add a `[dev]` extras group or a separate `requirements-dev.txt` and ensure test dependencies are documented separately from runtime dependencies.

### WR-04: pytest absent from runtime requirements but included alongside runtime deps

**File:** `requirements.txt:5`
**Issue:** `pytest==8.3.4` is pinned in `requirements.txt` alongside runtime dependencies (`fastmcp`, `uvicorn`, `simplejustwatchapi`, `python-dotenv`). The Dockerfile `COPY . .` followed by `pip install -r requirements.txt` will install `pytest` into the production image. This is unnecessary bloat and slightly increases the attack surface of the production container.

**Fix:** Split requirements into `requirements.txt` (runtime only) and `requirements-dev.txt` (test deps). Update the Dockerfile to install only `requirements.txt`. Run tests with `pip install -r requirements-dev.txt` in CI or locally.

---

## Info

### IN-01: .dockerignore excludes tests/ but Dockerfile does COPY . . before CMD

**File:** `.dockerignore:10`
**Issue:** `tests/` is correctly excluded from the Docker build context via `.dockerignore`. This is good practice. However, `Dockerfile` line 10 does `COPY . .` which copies the entire build context — since `.dockerignore` filters the context before it reaches the daemon, this works correctly. No defect, but worth noting for reviewers: the exclusion is at the context level, not a separate `COPY` step, so it is correct and intentional.

No fix needed. Confirming this is sound.

### IN-02: _subscribed_services accesses entry.offers without null guard

**File:** `tools.py:8-15`
**Issue:** `_subscribed_services(entry)` iterates `entry.offers` without checking if `offers` is `None` or absent. The `simplejustwatchapi` library is expected to always return an `offers` attribute (possibly an empty list), but this is an undocumented assumption. If the library ever returns an entry with `offers=None` (e.g. for a title with no streaming availability in the region), this raises `TypeError: 'NoneType' object is not iterable`.

Given this is a personal project using a third-party scraping library, defensive handling here is prudent.

**Fix:**
```python
def _subscribed_services(entry) -> list[str]:
    offers = entry.offers or []
    return list(dict.fromkeys(
        offer.package.name
        for offer in offers
        if offer.package.short_name in config.SUBSCRIPTIONS
        and offer.monetization_type in _SUBSCRIPTION_MONETIZATION
    ))
```

---

_Reviewed: 2026-06-07T00:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
