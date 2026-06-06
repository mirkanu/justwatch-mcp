# Requirements: JustWatch MCP Server

**Defined:** 2026-06-06
**Core Value:** Claude can recommend TV shows and movies that the user can actually watch tonight — filtered to their real UK streaming subscriptions.

## v1 Requirements

### MCP Server

- [ ] **MCP-01**: MCP server starts and serves a Streamable HTTP endpoint at `/mcp`
- [ ] **MCP-02**: Server is reachable at `justwatch-mcp.gsdlabs.dev/mcp` via Cloudflare Tunnel
- [ ] **MCP-03**: Endpoint is connectable from claude.ai Settings → Integrations as a custom MCP connector
- [ ] **MCP-04**: Endpoint works from the Claude iOS app

### Tools

- [ ] **TOOL-01**: Tool `search_content` — searches JustWatch by title/query, genre, and/or content type (show/movie); returns results filtered to user's subscriptions; GB locale only
- [ ] **TOOL-02**: Tool `check_title` — checks whether a specific title is available on any of the user's subscriptions; returns yes/no and which service(s)
- [ ] **TOOL-03**: Both tools return per result: title, content type (show/movie), streaming service(s) it's on
- [ ] **TOOL-04**: Results are filtered to user's hardcoded subscription list: Netflix, Disney+, Amazon Prime Video, Apple TV+, BBC iPlayer, ITV, Channel 4

### Configuration

- [ ] **CONF-01**: Subscription list is configurable via environment variable or config file (not hardwired in code)
- [ ] **CONF-02**: JustWatch region is fixed to `GB` in config

### Deployment

- [ ] **DEPL-01**: Service runs as a Docker Compose service on the existing Hetzner VPS
- [ ] **DEPL-02**: Service is managed by PM2 or Docker Compose with auto-restart
- [ ] **DEPL-03**: Cloudflare Tunnel ingress rule added for `justwatch-mcp.gsdlabs.dev`

## v2 Requirements

### Enhancements

- **ENH-01**: Cache JustWatch responses to reduce API calls for repeated queries
- **ENH-02**: Support additional free UK services (UKTV Play, Pluto TV, etc.)
- **ENH-03**: Return JustWatch deep link URL per result so Claude can include a "watch now" link

## Out of Scope

| Feature | Reason |
|---------|--------|
| Authentication / access control | Personal use only — Cloudflare Access available if ever needed |
| Watchlists | Not needed for recommendation use case |
| Non-GB regions | Single user, UK only |
| Content ratings, synopsis, scores | Claude handles these via its own knowledge |
| Recommendation logic | Claude's job, not the server's |
| Dynamic provider selection | Subscriptions are stable; hardcoded is simpler |
| stdio transport | Remote HTTP transport required for claude.ai connector |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| MCP-01 | Phase 1 | Pending |
| MCP-02 | Phase 2 | Pending |
| MCP-03 | Phase 2 | Pending |
| MCP-04 | Phase 2 | Pending |
| TOOL-01 | Phase 1 | Pending |
| TOOL-02 | Phase 1 | Pending |
| TOOL-03 | Phase 1 | Pending |
| TOOL-04 | Phase 1 | Pending |
| CONF-01 | Phase 1 | Pending |
| CONF-02 | Phase 1 | Pending |
| DEPL-01 | Phase 2 | Pending |
| DEPL-02 | Phase 2 | Pending |
| DEPL-03 | Phase 2 | Pending |

**Coverage:**
- v1 requirements: 13 total
- Mapped to phases: 13
- Unmapped: 0 ✓

---
*Requirements defined: 2026-06-06*
*Last updated: 2026-06-06 after initial definition*
