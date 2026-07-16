"""End-to-end tool tests through the real MCP protocol.

Uses FastMCP's in-memory Client against the assembled server, with pytest-httpx
intercepting all traffic that would go to kamernet.nl.
"""

from __future__ import annotations

import pytest
from fastmcp.client import Client
from fastmcp.exceptions import ToolError

from kamernet_mcp.server import create_server

SEARCH_URL_PREFIX = "https://kamernet.nl/huren/huurwoningen-utrecht"
DETAIL_URL = "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024"


async def test_search_listings_tool(httpx_mock, fast_client, search_html):
    httpx_mock.add_response(text=search_html)
    async with Client(create_server(fast_client)) as client:
        result = await client.call_tool(
            "search_listings", {"city": "Utrecht", "max_rent": 900, "sort": "newest"}
        )
    data = result.data
    assert data["total_results"] == 114
    assert data["has_more_pages"] is True
    assert len(data["listings"]) == 3
    assert data["listings"][0]["listing_id"] == 2393024
    assert data["listings"][0]["total_rent_eur"] == 800

    request = httpx_mock.get_requests()[0]
    assert str(request.url).startswith(SEARCH_URL_PREFIX)
    assert "maxRent=9" in str(request.url)  # €900 converted to Kamernet's ladder index
    assert "kamernet-mcp" in request.headers["user-agent"]


async def test_get_listing_tool(httpx_mock, fast_client, detail_html):
    httpx_mock.add_response(text=detail_html)
    async with Client(create_server(fast_client)) as client:
        result = await client.call_tool("get_listing", {"listing": DETAIL_URL})
    data = result.data
    assert data["listing_id"] == 2393024
    assert data["deposit_eur"] == 1600
    assert data["landlord"]["display_name"] == "Test Landlord"
    assert str(httpx_mock.get_requests()[0].url) == DETAIL_URL


async def test_get_listing_rejects_bare_id(fast_client):
    async with Client(create_server(fast_client)) as client:
        with pytest.raises(ToolError, match="full listing URL"):
            await client.call_tool("get_listing", {"listing": "2393024"})


async def test_get_new_listings_filters_by_since(httpx_mock, fast_client, search_html):
    httpx_mock.add_response(text=search_html)
    async with Client(create_server(fast_client)) as client:
        result = await client.call_tool(
            "get_new_listings", {"city": "Utrecht", "since": "2026-07-15T00:00:00"}
        )
    data = result.data
    # Fixture listings are new adverts available from 2026-07-16.
    assert len(data["new_listings"]) == 3


async def test_get_new_listings_invalid_since(fast_client):
    async with Client(create_server(fast_client)) as client:
        with pytest.raises(ToolError, match="ISO 8601"):
            await client.call_tool("get_new_listings", {"city": "Utrecht", "since": "yesterday"})


async def test_search_error_when_kamernet_blocks(httpx_mock, fast_client):
    httpx_mock.add_response(status_code=403)
    async with Client(create_server(fast_client)) as client:
        with pytest.raises(ToolError, match="blocked"):
            await client.call_tool("search_listings", {"city": "Utrecht"})


async def test_search_error_when_frontend_changed(httpx_mock, fast_client):
    httpx_mock.add_response(text="<html><body>new frontend without next data</body></html>")
    async with Client(create_server(fast_client)) as client:
        with pytest.raises(ToolError, match="__NEXT_DATA__"):
            await client.call_tool("search_listings", {"city": "Utrecht"})


async def test_filters_resource(fast_client):
    async with Client(create_server(fast_client)) as client:
        content = await client.read_resource("kamernet://filters")
    assert "room" in content[0].text
    assert "price_asc" in content[0].text


async def test_score_listing_prompt(fast_client):
    async with Client(create_server(fast_client)) as client:
        prompt = await client.get_prompt(
            "score-listing",
            {"listing_json": '{"rent": 800}', "budget_eur": "900", "preferred_location": "Utrecht"},
        )
    text = prompt.messages[0].content.text
    assert "0-100" in text
    assert "€900" in text
    assert "Utrecht" in text
    assert "geen internationals" in text  # bilingual deal-breaker detection
    assert '{"rent": 800}' in text


async def test_auth_tools_absent_without_credentials(fast_client, monkeypatch):
    monkeypatch.delenv("KAMERNET_EMAIL", raising=False)
    monkeypatch.delenv("KAMERNET_PASSWORD", raising=False)
    async with Client(create_server(fast_client)) as client:
        tools = {t.name for t in await client.list_tools()}
    assert "reply_to_listing" not in tools
    assert "account_status" not in tools


async def test_auth_tools_present_with_credentials(fast_client, monkeypatch):
    monkeypatch.setenv("KAMERNET_EMAIL", "test@example.com")
    monkeypatch.setenv("KAMERNET_PASSWORD", "secret")
    from kamernet_mcp import config

    config.get_settings.cache_clear()
    async with Client(create_server(fast_client)) as client:
        tools = {t.name: t for t in await client.list_tools()}
    assert "reply_to_listing" in tools
    assert tools["reply_to_listing"].annotations.destructiveHint is True
    assert tools["search_listings"].annotations.readOnlyHint is True
