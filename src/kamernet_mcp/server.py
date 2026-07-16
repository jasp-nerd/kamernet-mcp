"""FastMCP server assembly."""

from __future__ import annotations

from fastmcp import FastMCP

from kamernet_mcp import __version__
from kamernet_mcp.client import KamernetClient
from kamernet_mcp.config import get_settings
from kamernet_mcp.tools import account, reference, search


def create_server(client: KamernetClient | None = None) -> FastMCP:
    mcp = FastMCP(
        name="Kamernet",
        version=__version__,
        instructions=(
            "Search Kamernet.nl, the largest Dutch platform for rooms, studios and "
            "apartments. Start with search_listings (city + budget), then get_listing "
            "for full details of promising results. Use the score-listing prompt to "
            "rank candidates for the user. Note: listings often have both English and "
            "Dutch text, and landlords may restrict who can apply (students only, no "
            "internationals, etc.) — always check the description before recommending. "
            "Be polite: avoid tight polling loops; get_new_listings exists for "
            "monitoring."
        ),
    )
    search.register(mcp, client or KamernetClient())
    reference.register(mcp)
    if get_settings().auth_configured:
        account.register(mcp)
    return mcp


def run() -> None:
    create_server().run()  # stdio transport by default
