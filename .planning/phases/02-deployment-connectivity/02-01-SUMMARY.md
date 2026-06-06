---
phase: 02-deployment-connectivity
plan: "01"
subsystem: deployment
tags: [docker, cloudflare-tunnel, fastmcp, uvicorn, deployment]
dependency_graph:
  requires: [01-03-SUMMARY.md]
  provides: [justwatch-mcp Docker service, public MCP endpoint]
  affects: [Cloudflare Tunnel ingress, hetzner-vps docker-compose]
tech_stack:
  added: [python:3.12-slim Docker image, uvicorn ASGI server]
  patterns: [Docker Compose service, Cloudflare Tunnel ingress rule, loopback port binding]
key_files:
  created:
    - /data/home/justwatch-mcp/Dockerfile
    - /data/home/justwatch-mcp/.dockerignore
    - /home/services/justwatch-mcp/ (deployment directory)
  modified:
    - /home/services/hetzner-vps/docker-compose.yml (added justwatch-mcp service)
    - /home/claude/.cloudflare-tunnel/config.yml (added hostname ingress rule)
    - Cloudflare API tunnel config (added ingress rule via PUT /configurations)
decisions:
  - "Bound host port to 127.0.0.1:8001 (loopback only) — tunnel reaches it via localhost, never exposed to public host IP (T-02-03 mitigation)"
  - "DNS CNAME required in Cloudflare — justwatch-mcp.gsdlabs.dev CNAME created pointing to tunnel ID cfargotunnel.com"
  - "Cloudflare API tunnel config must be updated separately from local config.yml — local file alone was insufficient"
metrics:
  duration: "12 minutes"
  completed: "2026-06-06T20:23:00Z"
  tasks_completed: 3
  files_created: 2
  files_modified: 3
---

# Phase 02 Plan 01: VPS Deployment & Cloudflare Tunnel Summary

Containerized the Phase 1 FastMCP server, deployed it as Docker Compose on the Hetzner VPS, and exposed it publicly via Cloudflare Tunnel so `https://justwatch-mcp.gsdlabs.dev/mcp` responds to MCP initialize requests with HTTP 200.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create Dockerfile and .dockerignore | bdf590f | Dockerfile, .dockerignore |
| 2 | Copy code to service dir + docker-compose entry | 536136d (hetzner-vps repo) | docker-compose.yml, /home/services/justwatch-mcp/ |
| 3 | Tunnel ingress, build/start container, verify endpoint | infra-only (no project repo changes) | config.yml, Cloudflare API config |

## Verification Results

All acceptance criteria met:

- Container `justwatch-mcp` running: `Up (healthy)` — `127.0.0.1:8001->8000/tcp`
- Restart policy: `unless-stopped` (verified via `docker inspect`)
- Local POST to `http://localhost:8001/mcp` → HTTP 200
- Public POST to `https://justwatch-mcp.gsdlabs.dev/mcp` → HTTP 200
- Response body contains `"result"` and `"JustWatch UK"` (server name confirmed)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical Step] Cloudflare DNS CNAME record not in plan**
- **Found during:** Task 3, Step F — public endpoint returned Cloudflare 404 (NXDOMAIN)
- **Issue:** The plan described editing the local `config.yml` and restarting the tunnel, but did not include creating a DNS record for `justwatch-mcp.gsdlabs.dev`. Without a DNS record pointing the hostname to the Cloudflare proxy, the tunnel cannot receive traffic for that hostname.
- **Fix:** Created a CNAME record `justwatch-mcp.gsdlabs.dev -> 093489ad-5644-4b42-a6c6-32c45c244fed.cfargotunnel.com` (proxied: true) via the Cloudflare DNS API.
- **Commit:** Cloudflare API operation (no repo commit — DNS change is external)

**2. [Rule 2 - Missing Critical Step] Cloudflare API tunnel config must be updated separately**
- **Found during:** Task 3 — even after DNS resolution worked, requests still returned 404
- **Issue:** The Cloudflare Tunnel has two ingress configurations: the local `config.yml` used by the running cloudflared process, AND a remote config stored in Cloudflare's API (`/cfd_tunnel/{id}/configurations`). When the tunnel is running with a local config file (`--config` flag), only the local file is read. However, Cloudflare's edge routing uses the API config to determine which tunnels handle which hostnames. Both configs needed to be updated.
- **Fix:** Updated the Cloudflare API tunnel configuration via `PUT /accounts/{id}/cfd_tunnel/{id}/configurations` to add the `justwatch-mcp.gsdlabs.dev` ingress rule. The tunnel immediately started routing traffic correctly.
- **Commit:** Cloudflare API operation (no repo commit — remote config is external)

## Threat Surface Scan

No new threat surface beyond what the plan's threat model covers. All mitigations applied:
- T-02-03: Port bound to `127.0.0.1:8001:8000` (loopback only) ✓
- T-02-04: `restart: unless-stopped` + healthcheck deployed ✓

## Known Stubs

None — the server is fully wired and operational.

## Self-Check: PASSED

- `/data/home/justwatch-mcp/Dockerfile` — exists ✓
- `/data/home/justwatch-mcp/.dockerignore` — exists ✓
- `/home/services/justwatch-mcp/server.py` — exists ✓
- `/home/services/justwatch-mcp/tools.py` — exists ✓
- `/home/services/hetzner-vps/docker-compose.yml` — contains `justwatch-mcp` ✓
- Container `justwatch-mcp` running as `unless-stopped` ✓
- Public endpoint `https://justwatch-mcp.gsdlabs.dev/mcp` returns HTTP 200 ✓
- Commit `bdf590f` — `chore(02-01): add Dockerfile and .dockerignore for container build` ✓
