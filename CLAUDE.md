<!-- GSD:project-start source:PROJECT.md -->
## Project

**JustWatch MCP Server**

A personal remote MCP server deployed on the Hetzner VPS that queries JustWatch UK streaming availability and exposes it as tools connectable from claude.ai (including the iOS app). The server answers one question: "is this content available on my specific streaming subscriptions right now?" — Claude handles all the recommendation reasoning, age-appropriateness judgement, and content details.

**Core Value:** Claude can recommend TV shows and movies that the user can actually watch tonight — filtered to their real UK streaming subscriptions, not hypotheticals.

### Constraints

- **Stack**: Python + FastMCP — required by the JustWatch Python library
- **Transport**: Streamable HTTP MCP endpoint — required for claude.ai remote connector support
- **Region**: GB only — JustWatch queries hardcoded to `GB` locale
- **Subscriptions**: Hardcoded at deploy time — personal use, no dynamic provider selection
- **VPS memory**: 3.7GB total, ~1.8GB free — service must be lightweight (FastAPI/uvicorn, minimal footprint)
- **No new auth code**: Personal use; use Cloudflare Access if a login gate is ever needed
<!-- GSD:project-end -->

<!-- GSD:stack-start source:STACK.md -->
## Technology Stack

Technology stack not yet documented. Will populate after codebase mapping or first phase.
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, `.github/skills/`, or `.codex/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
