# Roadmap: JustWatch MCP Server

## Overview

Build a lightweight Python MCP server that queries JustWatch UK streaming availability and expose it as a remote Streamable HTTP connector on the Hetzner VPS. Phase 1 delivers a working server with both tools implemented and locally verified. Phase 2 deploys it to production and confirms it is reachable from claude.ai and the iOS app.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Server & Tools** - Build the MCP server with both JustWatch tools implemented and locally verified
- [ ] **Phase 2: Deployment & Connectivity** - Deploy to Hetzner VPS via Docker Compose and verify claude.ai connectivity

## Phase Details

### Phase 1: Server & Tools
**Goal**: A working MCP server with both tools implemented, subscription filtering active, and local tests passing
**Depends on**: Nothing (first phase)
**Requirements**: MCP-01, TOOL-01, TOOL-02, TOOL-03, TOOL-04, CONF-01, CONF-02
**Success Criteria** (what must be TRUE):
  1. Running `uvicorn` locally serves a `/mcp` Streamable HTTP endpoint
  2. `search_content` returns results filtered to the hardcoded UK subscription list (Netflix, Disney+, Amazon Prime Video, Apple TV+, BBC iPlayer, ITV, Channel 4)
  3. `check_title` returns whether a specific title is available and names the service(s) it is on
  4. Each result includes title, content type (show/movie), and the streaming service(s)
  5. Subscription list and GB region are configurable via environment variable — not hardwired in code
**Plans**: 3 plans
Plans:
**Wave 1**
- [x] 01-01-PLAN.md — Foundation: venv, pinned deps, env-driven config (CONF-01/02), pytest scaffold + fixtures

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 01-02-PLAN.md — Tools: search_content + check_title with subscription filtering (TOOL-01/02/03/04), TDD

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 01-03-PLAN.md — Server wiring: FastMCP /mcp Streamable HTTP endpoint + smoke test (MCP-01)

### Phase 2: Deployment & Connectivity
**Goal**: The service is live on the VPS, reachable at `justwatch-mcp.gsdlabs.dev/mcp`, and connectable from claude.ai and the iOS app
**Depends on**: Phase 1
**Requirements**: MCP-02, MCP-03, MCP-04, DEPL-01, DEPL-02, DEPL-03
**Success Criteria** (what must be TRUE):
  1. Docker Compose service starts and auto-restarts on the Hetzner VPS
  2. `https://justwatch-mcp.gsdlabs.dev/mcp` responds correctly via Cloudflare Tunnel
  3. Adding the URL in claude.ai Settings → Integrations establishes a working MCP connection
  4. A search query issued from the Claude iOS app returns streaming availability results
**Plans**: 2 plans
Plans:
**Wave 1**
- [x] 02-01-PLAN.md — Containerize + deploy: Dockerfile, docker-compose service (DEPL-01/02), Cloudflare Tunnel ingress (DEPL-03), public /mcp live (MCP-02)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 02-02-PLAN.md — Connectivity: add custom connector in claude.ai (MCP-03) + verify from iOS app (MCP-04) [checkpoint]

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Server & Tools | 0/3 | Not started | - |
| 2. Deployment & Connectivity | 0/2 | Not started | - |
