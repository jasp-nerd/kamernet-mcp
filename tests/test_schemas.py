"""Guardrails against accidental tool-schema drift.

An MCP tool's schema IS its public API — agents break silently when names or
required parameters change. Update these assertions deliberately.
"""

from fastmcp.client import Client

from kamernet_mcp.server import create_server


async def test_public_tool_surface_is_stable(fast_client):
    async with Client(create_server(fast_client)) as client:
        tools = {t.name: t for t in await client.list_tools()}

    assert set(tools) == {"search_listings", "get_listing", "get_new_listings"}

    search = tools["search_listings"].inputSchema
    assert search["required"] == ["city"]
    assert set(search["properties"]) == {
        "city",
        "max_rent",
        "min_size",
        "radius_km",
        "listing_types",
        "sort",
        "page",
    }

    get_listing = tools["get_listing"].inputSchema
    assert get_listing["required"] == ["listing"]

    new_listings = tools["get_new_listings"].inputSchema
    assert set(new_listings["required"]) == {"city", "since"}


async def test_every_tool_has_meaningful_description(fast_client):
    async with Client(create_server(fast_client)) as client:
        tools = await client.list_tools()
    for tool in tools:
        assert tool.description and len(tool.description) > 60, (
            f"{tool.name} needs a real description — it's the agent's only documentation"
        )
