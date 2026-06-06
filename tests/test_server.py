"""Smoke tests for the MCP server — verifies the /mcp endpoint responds and
both tools are registered. No real uvicorn process needed; tests run in-process."""

import asyncio
import warnings

import pytest

import server


def test_mcp_endpoint():
    """POST /mcp with an MCP initialize request must return non-404 and non-5xx."""
    from starlette.testclient import TestClient

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with TestClient(server.app) as client:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "0"},
                },
            }
            resp = client.post(
                "/mcp",
                json=payload,
                headers={"Accept": "application/json, text/event-stream"},
            )

    # Must NOT be 404 — the /mcp route exists and the MCP app handled it.
    assert resp.status_code != 404
    assert resp.status_code < 500


def test_tools_registered():
    """Both search_content and check_title must be registered MCP tools."""
    from fastmcp import Client

    async def _list_tools():
        async with Client(server.mcp) as client:
            return {t.name for t in await client.list_tools()}

    tool_names = asyncio.run(_list_tools())
    assert "search_content" in tool_names
    assert "check_title" in tool_names
