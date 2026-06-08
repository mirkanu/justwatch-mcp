# JustWatch MCP Server

> **Personal project:** This was built to solve a specific problem for the author. It works for that purpose. It has not been tested for general deployment and is not actively maintained — use it as inspiration or a starting point, not a supported tool.

> **100% AI-generated:** No code was written by hand. Every file was produced by [Claude Code](https://claude.ai/claude-code) via the [GSD workflow](https://github.com/open-gsd/gsd-core). The author is a non-programmer building personal tools with AI. PRs are welcome — if one arrives, Claude Code will review and merge it. Issues are unlikely to receive a response.

A remote MCP (Model Context Protocol) server that lets Claude recommend TV shows and movies you can actually watch tonight by checking your UK streaming subscriptions via JustWatch. Instead of guessing what might be available on Netflix or Disney+, Claude gets real-time availability data from your actual subscriptions and can filter recommendations accordingly.

- **Two tools for Claude:** `search_content` to find movies/shows across your subscriptions, and `check_title` to verify a specific title is available
- **Personal subscription filter:** Only returns results from streaming services you're actually subscribed to (configured at deploy time)
- **Region-locked to UK:** JustWatch queries are hardcoded to GB locale, matching UK streaming availability
- **Lightweight deployment:** Runs as a FastAPI/uvicorn server with minimal memory footprint, suitable for small VPS environments

> **Tip:** Not sure where to start? Paste the link to this page into [Claude](https://claude.ai), [ChatGPT](https://chat.openai.com), or any AI assistant and ask it to walk you through the setup. These tools can read GitHub pages and guide you step by step.

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mirkanu/justwatch-mcp.git
   cd justwatch-mcp
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure your streaming subscriptions:**
   - Copy `.env.example` to `.env`
   - Edit `SUBSCRIPTIONS` to include your streaming service short names (e.g., `nfx,dnp,amp` for Netflix, Disney+, Amazon Prime)
   - See JustWatch provider short names in the config module documentation

4. **Start the MCP server:**
   ```bash
   python server.py
   ```
   The server will run on `http://127.0.0.1:8000/mcp`

5. **Connect Claude:**
   - Add a new remote connector in Claude's settings pointing to your server's `/mcp` endpoint
   - The two tools `search_content` and `check_title` will now be available for Claude to use

## Stack

- Python 3.10+
- FastMCP (MCP server framework)
- FastAPI + Uvicorn (HTTP server)
- simplejustwatchapi (JustWatch API client)
- python-dotenv (environment configuration)