"""Scripted live demo of kamernet-mcp for the README GIF (recorded with VHS).

Runs the real MCP tools against live kamernet.nl and pretty-prints what an
AI agent receives. Nothing here is faked; every listing is pulled live.

Usage: uv run python scripts/demo.py
"""

from __future__ import annotations

import asyncio
import sys

from fastmcp.client import Client

from kamernet_mcp.server import create_server

ORANGE = "\033[38;5;208m"
DIM = "\033[2m"
BOLD = "\033[1m"
GREEN = "\033[38;5;42m"
RESET = "\033[0m"


def type_out(text: str, color: str = "") -> None:
    print(f"{color}{text}{RESET}")


async def ask(client: Client, label: str, tool: str, args: dict) -> dict:
    print()
    type_out(f"you ▸ {label}", BOLD)
    type_out(f"      calling {tool}({', '.join(f'{k}={v!r}' for k, v in args.items())})", DIM)
    result = await client.call_tool(tool, args)
    return result.data


async def main() -> None:
    print()
    type_out("  🏠 kamernet-mcp — live demo", f"{BOLD}{ORANGE}")
    type_out("     the same data your AI agent gets, pulled live from kamernet.nl", DIM)

    async with Client(create_server()) as client:
        data = await ask(
            client,
            "Find rooms in Utrecht under €900, at least 14 m²",
            "search_listings",
            {"city": "Utrecht", "max_rent": 900, "min_size": 14, "sort": "newest"},
        )
        listings = data["listings"]
        type_out(f"      → {data['total_results']} matches, newest first:", GREEN)
        for item in listings[:4]:
            rent = f"€{int(item['total_rent_eur'])}"
            size = f"{int(item['surface_m2'])} m²"
            util = "incl. bills" if item.get("utilities_included") else "excl. bills"
            print(
                f"        {ORANGE}•{RESET} {item['street']}, {item['city']}  "
                f"{BOLD}{rent}{RESET} {DIM}({size}, {item['listing_type']}, {util}){RESET}"
            )

        first = listings[0]
        details = await ask(
            client,
            f"Open the newest one — {first['street']}",
            "get_listing",
            {"listing": first["url"]},
        )
        landlord = details["landlord"]
        type_out("      → full details for the agent to reason over:", GREEN)
        print(f"        {DIM}rent{RESET}         €{int(details.get('total_rent_eur', 0))}/month")
        if details.get("deposit_eur"):
            print(f"        {DIM}deposit{RESET}      €{int(details['deposit_eur'])}")
        if details.get("energy_label"):
            print(f"        {DIM}energy label{RESET} {details['energy_label']}")
        reg = details.get("registration_allowed")
        if reg is not None:
            print(f"        {DIM}registration{RESET} {'✓ allowed' if reg else '✗ not allowed'}")
        if landlord.get("display_name"):
            # Landlord name redacted in the demo — this GIF is public and the
            # project's own policy is not to republish personal data.
            resp = landlord.get("response_rate")
            verified = "verified, " if landlord.get("bank_verified") else ""
            resp_txt = f"responds to {int(resp)}%" if resp else "response rate n/a"
            print(f"        {DIM}landlord{RESET}     {verified}{resp_txt}")
        desc = details.get("description_en") or details.get("description_nl") or ""
        snippet = " ".join(desc.split())[:80]
        if snippet:
            print(f"        {DIM}description{RESET}  “{snippet}…”")

        print()
        type_out("  ↳ your agent reads all of this (in Dutch and English), checks the", DIM)
        type_out("    description for deal-breakers, and ranks it for you.", DIM)
        print()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
