---
phase: 01-server-tools
plan: 03
subsystem: server
tags: [python, fastmcp, mcp, streamable-http, smoke-test]
dependency_graph:
  requires: [01-01, 01-02]
  provides: [server-module, mcp-endpoint, asgi-app]
  affects: [phase-02-deployment]
tech_stack:
  added: []
  patterns:
    - FastMCP @mcp.tool decorator wrappers delegating to pure tools.py functions
    - mcp.http_app(path="/mcp") for module-level ASGI app (uvicorn server:app)
    - Literal["movie","show"]|None annotation for schema-level input validation
    - Starlette TestClient context-managed for lifespan startup in smoke tests
    - asyncio.run() wrapping FastMCP in-memory Client to avoid pytest-asyncio dependency
key_files:
  created:
    - server.py
    - tests/test_server.py
  modified: []
decisions:
  - "Sync asyncio.run() wrapper for FastMCP Client test — avoids pytest-asyncio dependency while still exercising in-memory tool registration"
  - "Thin @mcp.tool wrappers delegate to tools.py — preserves tested logic as single source of truth, MCP surface isolated in server.py"
  - "Explicit path=/mcp in http_app — avoids trailing-slash 404 (research Pitfall 3)"
metrics:
  duration: ~180s
  completed: "2026-06-06"
  tasks_completed: 2
  files_created: 2
---

# Phase 1 Plan 3: FastMCP Server Wiring and Endpoint Smoke Test Summary

FastMCP HTTP server wiring two thin tool wrappers to tools.py over Streamable HTTP at /mcp, with an in-process smoke test proving the endpoint responds (non-404) to an MCP initialize request.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create server.py registering both tools over Streamable HTTP at /mcp | adbee26 | server.py |
| 2 | Add /mcp endpoint smoke test (MCP-01) | c402a63 | tests/test_server.py |

## What Was Built

### server.py

FastMCP app with two `@mcp.tool` wrappers delegating to `tools.py`:

```python
from fastmcp import FastMCP
import tools

mcp = FastMCP("JustWatch UK")

@mcp.tool
def search_content(query: str, content_type: Literal["movie", "show"] | None = None) -> list[dict]: ...

@mcp.tool
def check_title(title: str) -> dict: ...

app = mcp.http_app(path="/mcp")  # module-level ASGI for uvicorn server:app
```

**Local run command:** `.venv/bin/uvicorn server:app --host 0.0.0.0 --port 8000`

### Registered MCP Tools

| Tool | Description |
|------|-------------|
| `search_content` | Search for movies/TV shows on subscribed UK services. Args: `query` (str), `content_type` (`"movie"` | `"show"` | null). Returns list of `{title, type, services}`. |
| `check_title` | Check specific title availability. Args: `title` (str). Returns `{available, title, services}`. |

### /mcp Endpoint

- Path: `/mcp` (explicit, avoids trailing-slash 404)
- Transport: Streamable HTTP (MCP-spec compliant)
- Protocol: JSON-RPC 2.0 over SSE response stream
- Protocol version: `2024-11-05`

### FastMCP 3.4.2 Specifics for Phase 2

- `mcp.http_app(path="/mcp")` returns a Starlette ASGI app — pass directly to uvicorn
- Use `with TestClient(server.app) as client:` context manager to trigger lifespan startup events
- `FastMCP` in-memory `Client` import: `from fastmcp import Client` — accepts the `mcp` object directly (not `app`)
- `starlette.testclient` warns about `httpx` deprecation (recommends `httpx2`) — benign for tests, suppress with `warnings.filterwarnings("ignore")`

## Full Test Suite Results

```
12 passed, 1 warning in 1.18s
  tests/test_config.py (5 tests)
  tests/test_server.py (2 tests — endpoint smoke + tool registration)
  tests/test_tools.py (5 tests)
```

## Deviations from Plan

### Auto-added: asyncio.run() wrapper instead of pytest-asyncio

- **Found during:** Task 2
- **Issue:** `pytest-asyncio` not in requirements.txt; adding it would expand the dependency footprint for a test-only concern
- **Fix:** Wrapped the async `Client` test in `asyncio.run()` inside a sync test function — same coverage, zero new dependencies
- **Rule:** Rule 2 (avoided adding unnecessary dependency) — plan already noted this as acceptable path
- **Files modified:** tests/test_server.py

## Known Stubs

None — server.py delegates to fully-implemented tools.py functions. All tool logic was implemented and tested in Plan 02.

## Threat Flags

None — no new network endpoints beyond `/mcp` (already in threat model as T-01-08). No new auth paths, file access, or schema changes.

## Self-Check: PASSED

- `server.py` exists: FOUND
- `tests/test_server.py` exists: FOUND
- `server.py` contains `mcp = FastMCP(`: FOUND
- `server.py` contains `@mcp.tool` (2 occurrences): FOUND
- `server.py` contains `app = mcp.http_app(path="/mcp")`: FOUND
- `server.py` contains `Literal["movie", "show"]`: FOUND
- `server.py` contains `import tools` and delegates via `tools.search_content` / `tools.check_title`: FOUND
- `tests/test_server.py` contains `def test_mcp_endpoint`: FOUND
- `tests/test_server.py` posts to `"/mcp"` and asserts `status_code != 404`: FOUND
- `.venv/bin/python -c "import server; assert callable(server.app)"` exits 0: CONFIRMED
- `.venv/bin/pytest tests/test_server.py -x -q` exits 0: CONFIRMED (2 passed)
- `.venv/bin/pytest tests/ -q` exits 0: CONFIRMED (12 passed)
- Commit adbee26: FOUND
- Commit c402a63: FOUND
