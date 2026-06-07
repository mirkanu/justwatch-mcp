---
phase: 02-deployment-connectivity
verified: 2026-06-07T00:00:00Z
status: human_needed
score: 6/7 must-haves verified
overrides_applied: 0
human_verification:
  - test: "Confirm the custom MCP connector shows as connected in claude.ai Settings → Connectors and both web and iOS return streaming results"
    expected: "Connector listed as connected; a chat in the web client returns JustWatch UK tool results; the iOS app returns the same"
    why_human: "Requires the user's logged-in claude.ai account and iOS device — cannot be verified programmatically from the VPS"
---

# Phase 02: Deployment & Connectivity Verification Report

**Phase Goal:** Deploy the FastMCP server to the Hetzner VPS and connect it to claude.ai
**Verified:** 2026-06-07
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| #  | Truth | Status | Evidence |
|----|-------|--------|---------|
| 1  | A Docker container named justwatch-mcp is running on the VPS | VERIFIED | `docker ps` output: `justwatch-mcp Up 12 hours (healthy)` |
| 2  | The container auto-restarts on crash or VPS reboot | VERIFIED | `docker inspect` restart policy = `unless-stopped`; `restart: unless-stopped` in docker-compose.yml |
| 3  | The MCP endpoint is reachable at https://justwatch-mcp.gsdlabs.dev/mcp | VERIFIED | POST initialize to public URL returns HTTP 200 |
| 4  | A POST initialize to the public URL returns a JSON-RPC result (HTTP 200), not a Cloudflare 404 | VERIFIED | Response body contains `"result"` and `"serverInfo":{"name":"JustWatch UK","version":"3.4.2"}` |
| 5  | Both search_content and check_title tools are advertised by the public endpoint | VERIFIED | tools/list via public URL (with session ID) returns both tools |
| 6  | The endpoint is added as a custom connector in claude.ai and shows as connected | UNCERTAIN | SUMMARY claims user confirmed connected; cannot verify from VPS — requires human |
| 7  | A search query from the Claude iOS app returns streaming availability results | UNCERTAIN | SUMMARY claims iOS verified; cannot verify from VPS — requires human |

**Score:** 5/7 truths fully machine-verified (6th and 7th require human confirmation; SUMMARY claims both passed)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `/data/home/justwatch-mcp/Dockerfile` | Container build recipe with uvicorn | VERIFIED | Exists; contains `FROM python:3.12-slim`, `CMD ["uvicorn", "server:app", ...]`, `pip install`, curl install |
| `/data/home/justwatch-mcp/.dockerignore` | Excludes tests/, .planning/, dev artifacts | VERIFIED | Exists; contains `tests/`, `.planning/`, `.venv/`, `.git/` |
| `/home/services/hetzner-vps/docker-compose.yml` | justwatch-mcp service with restart + port 8001 | VERIFIED | Contains `justwatch-mcp:` service, `127.0.0.1:8001:8000`, `restart: unless-stopped`, `SUBSCRIPTIONS=nfx,dnp,amp,atp,bbc,itv,al4` |
| `/home/claude/.cloudflare-tunnel/config.yml` | Ingress rule for justwatch-mcp.gsdlabs.dev → localhost:8001 | VERIFIED | `hostname: justwatch-mcp.gsdlabs.dev` + `service: http://localhost:8001` present; catch-all `http_status:404` remains final entry |
| `/home/services/justwatch-mcp/` | Deployment directory with server.py, tools.py, config.py, Dockerfile | VERIFIED | Contains: CLAUDE.md, config.py, Dockerfile, pytest.ini, requirements.txt, server.py, tools.py; no tests/ or .planning/ |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| Cloudflare edge (justwatch-mcp.gsdlabs.dev) | localhost:8001 | Tunnel ingress rule in config.yml | VERIFIED | Rule present in config; public POST returns HTTP 200 end-to-end |
| Host port 8001 | Container port 8000 | docker-compose ports mapping | VERIFIED | `127.0.0.1:8001:8000` in compose file; local POST to localhost:8001 returns HTTP 200 |
| Container port 8000 | FastMCP /mcp app | uvicorn server:app | VERIFIED | Dockerfile CMD is `uvicorn server:app --host 0.0.0.0 --port 8000`; initialize response confirms server identity |
| claude.ai connector | https://justwatch-mcp.gsdlabs.dev/mcp | Custom connector URL in Settings → Integrations | UNCERTAIN | Cannot verify from VPS; SUMMARY claims user confirmed connected |
| Claude iOS app | The same connector | Connector sync across claude.ai clients | UNCERTAIN | Cannot verify from VPS; SUMMARY claims iOS verified |

### Data-Flow Trace (Level 4)

Not applicable to this phase — phase delivers deployment infrastructure and connectivity, not UI components rendering dynamic data. The FastMCP server itself was verified in Phase 1; this phase verifies it is reachable and connected.

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Container running and healthy | `docker ps --filter name=justwatch-mcp` | `justwatch-mcp Up 12 hours (healthy)` | PASS |
| Restart policy set | `docker inspect --format '{{.HostConfig.RestartPolicy.Name}}' justwatch-mcp` | `unless-stopped` | PASS |
| Local endpoint responds | `curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8001/mcp ...initialize...` | `200` | PASS |
| Public endpoint responds | `curl -s -o /dev/null -w "%{http_code}" -X POST https://justwatch-mcp.gsdlabs.dev/mcp ...initialize...` | `200` | PASS |
| Public endpoint returns valid JSON-RPC | Full response body check | Contains `"result"` and `"name":"JustWatch UK"` | PASS |
| Both tools advertised publicly | tools/list with session ID via public URL | Response contains `search_content` and `check_title` | PASS |
| claude.ai connector connected | UI check in browser/iOS | N/A — cannot automate | SKIP |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|---------|
| DEPL-01 | 02-01 | Service runs as Docker Compose service on VPS | SATISFIED | `justwatch-mcp` service in docker-compose.yml; container Up |
| DEPL-02 | 02-01 | Auto-restart via Docker Compose | SATISFIED | `restart: unless-stopped` in compose + docker inspect confirms |
| DEPL-03 | 02-01 | Cloudflare Tunnel ingress rule for justwatch-mcp.gsdlabs.dev | SATISFIED | Rule in config.yml; public endpoint responds |
| MCP-02 | 02-01 | Server reachable at justwatch-mcp.gsdlabs.dev/mcp via Cloudflare Tunnel | SATISFIED | POST initialize returns HTTP 200 with valid JSON-RPC result |
| MCP-03 | 02-02 | Connectable from claude.ai Settings → Integrations | NEEDS HUMAN | SUMMARY claims confirmed by user; cannot verify programmatically |
| MCP-04 | 02-02 | Works from Claude iOS app | NEEDS HUMAN | SUMMARY claims confirmed by user; cannot verify programmatically |

**Note on REQUIREMENTS.md traceability table:** All requirement status fields still read "Pending" in REQUIREMENTS.md — the table was not updated after Phase 2 execution. This is a documentation gap, not a functional gap; the codebase evidence confirms DEPL-01, DEPL-02, DEPL-03, and MCP-02 are satisfied.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| None found | — | — | — | — |

No TODO/FIXME/stub patterns found in server.py, tools.py, or config.py.

### Human Verification Required

#### 1. claude.ai Connector Connected (MCP-03)

**Test:** Open claude.ai → Settings → Connectors. Confirm the JustWatch UK connector (URL: https://justwatch-mcp.gsdlabs.dev/mcp) appears as connected/enabled. Open a new chat and confirm the `search_content` and `check_title` tools are listed as available from the connector.
**Expected:** Connector listed as connected; tools visible in a new chat; a test query like "search JustWatch UK for Bluey" returns streaming service results without an error.
**Why human:** Requires the user's logged-in claude.ai Pro/Max account — cannot be accessed from the VPS.

#### 2. Claude iOS App Returns Results (MCP-04)

**Test:** Open the Claude iOS app signed into the same account. Start a new chat and ask a streaming availability question (e.g., "Search my JustWatch subscriptions for Paddington"). Confirm the iOS app invokes the JustWatch UK connector and returns a result listing title and streaming service(s).
**Expected:** The iOS app returns streaming-availability results (not "tool unavailable" or a connection error).
**Why human:** Requires the user's iOS device and claude.ai account — cannot be verified from the VPS.

### Gaps Summary

No blocking gaps. All infrastructure artifacts exist, are substantive, and are wired correctly. The public MCP endpoint is live, healthy, returning valid JSON-RPC responses, and advertising both required tools. The two remaining uncertainties (MCP-03, MCP-04) are inherently human-only verifications — they require the user's claude.ai account and iOS device. The SUMMARY documents user confirmation of both. The automated infrastructure that enables them is fully verified.

---

_Verified: 2026-06-07_
_Verifier: Claude (gsd-verifier)_
