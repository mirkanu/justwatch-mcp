from typing import Literal

from fastmcp import FastMCP

import tools

mcp = FastMCP("JustWatch UK")


@mcp.tool
def search_content(
    query: str,
    content_type: Literal["movie", "show"] | None = None,
) -> list[dict]:
    """Search for movies and TV shows available on your UK streaming subscriptions.

    Returns a list of {title, type, services}. `services` lists only the
    streaming services you are subscribed to that currently carry the title.
    """
    return tools.search_content(query, content_type)


@mcp.tool
def check_title(title: str) -> dict:
    """Check whether a specific title is on your UK streaming subscriptions.

    Returns {available, title, services}.
    """
    return tools.check_title(title)


# Module-level ASGI app — required so `uvicorn server:app` works.
# Explicit path="/mcp" avoids the trailing-slash 404 (research Pitfall 3).
app = mcp.http_app(path="/mcp")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
