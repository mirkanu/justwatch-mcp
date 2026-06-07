# JustWatch MCP Server

## What This Is

A personal remote MCP server deployed on the Hetzner VPS that queries JustWatch UK streaming availability and exposes it as tools connectable from claude.ai (including the iOS app). The server answers one question: "is this content available on my specific streaming subscriptions right now?" — Claude handles all the recommendation reasoning, age-appropriateness judgement, and content details.

## Core Value

Claude can recommend TV shows and movies that the user can actually watch tonight — filtered to their real UK streaming subscriptions, not hypotheticals.

## Requirements

### Validated

- [x] MCP server accessible via Streamable HTTP at `justwatch-mcp.gsdlabs.dev/mcp` — *Validated in Phase 01 + 02*
- [x] Tool: search JustWatch by title/query/genre/type → returns results filtered to user's subscriptions (GB only) — *Validated in Phase 01*
- [x] Tool: check a specific title → returns whether it's available and on which subscription — *Validated in Phase 01*
- [x] Results include: title, content type (show/movie), which streaming service(s) it's on — *Validated in Phase 01*
- [x] User's subscriptions hardcoded in server config: Netflix, Disney+, Amazon Prime Video, Apple TV+, BBC iPlayer, ITV, Channel 4 — *Validated in Phase 01*
- [x] Free UK TV licence services included (BBC iPlayer, ITV, Channel 4) — *Validated in Phase 01*
- [x] Connectable from claude.ai Settings → Integrations as a custom MCP connector — *Validated in Phase 02*
- [x] Works from the Claude iOS app — *Validated in Phase 02*

### Active

(All requirements validated — see above)

### Out of Scope

- Authentication/access control — personal use only, Cloudflare Access gate if needed later
- Watchlists or user account management — just search/availability
- Non-GB regions — UK only
- Content ratings, synopsis, scores — Claude handles these via its own knowledge
- Recommendation logic — Claude's job, not the server's

## Context

- **Existing infra**: Hetzner CAX11 VPS with existing Cloudflare Tunnel reverse proxy at `gsdlabs.dev`. New service follows the existing pattern: Docker Compose service + Cloudflare Tunnel ingress rule.
- **Reference implementation**: [kkrizka/mcp-justwatch](https://github.com/kkrizka/mcp-justwatch) — same library, stdio transport. We're adapting to HTTP transport.
- **JustWatch library**: `simple-justwatch-python-api` — GraphQL-based, no API key needed, already proven by the reference project.
- **Primary use case**: "Suggest TV shows I (a dad) can watch with my 6 and 9 year old daughters" — Claude needs to know what's actually available on the user's subscriptions to filter its recommendations.
- **Transport requirement**: Streamable HTTP (not stdio) so it works as a remote connector on claude.ai web and iOS.

## Constraints

- **Stack**: Python + FastMCP — required by the JustWatch Python library
- **Transport**: Streamable HTTP MCP endpoint — required for claude.ai remote connector support
- **Region**: GB only — JustWatch queries hardcoded to `GB` locale
- **Subscriptions**: Hardcoded at deploy time — personal use, no dynamic provider selection
- **VPS memory**: 3.7GB total, ~1.8GB free — service must be lightweight (FastAPI/uvicorn, minimal footprint)
- **No new auth code**: Personal use; use Cloudflare Access if a login gate is ever needed

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python + FastMCP over TypeScript | JustWatch library is Python-only; FastMCP natively supports Streamable HTTP | Validated — Phase 01 |
| Subscriptions hardcoded in config | Personal use — no need for dynamic provider management | Validated — Phase 01 |
| Claude handles ratings/synopsis | Keeps MCP server focused; Claude already knows this data | Validated — Phase 01 |
| Two tools (search + check specific title) | Search for discovery, check for verification when Claude already knows a title | Validated — Phase 01 |
| Host port bound to 127.0.0.1:8001 (loopback only) | Prevents direct VPS access; tunnel is the only path in | Validated — Phase 02 |
| Cloudflare API config updated alongside local config.yml | Local config.yml alone is insufficient; edge routing uses the API config | Validated — Phase 02 |
| No authentication on MCP endpoint | Personal use; Cloudflare Access can be added at the edge if needed later | Validated — Phase 02 |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Phase 02 complete — server deployed to Hetzner VPS, live at justwatch-mcp.gsdlabs.dev/mcp, connected to claude.ai and verified on iOS.
Last updated: 2026-06-07*
