"""Refresh tests/fixtures/ from live kamernet.nl (two polite requests).

Fetches one search page and the first listing's detail page, trims the payloads
to a few listings, and scrubs personal data (landlord name, exact address,
descriptions) before writing the fixtures.

Usage: uv run python scripts/update_fixtures.py
"""

from __future__ import annotations

import asyncio
import json
import re
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from kamernet_mcp.client import build_search_url, parse_next_data
from kamernet_mcp.config import DEFAULT_USER_AGENT

FIXTURES = Path(__file__).parent.parent / "tests" / "fixtures"


def wrap(payload: dict, title: str) -> str:
    return (
        f"<!DOCTYPE html><html><head><title>{title}</title></head><body>"
        '<div id="__next"></div>'
        f'<script id="__NEXT_DATA__" type="application/json">'
        f"{json.dumps(payload, ensure_ascii=False)}</script>"
        "</body></html>"
    )


def sanitize_detail(details: dict) -> dict:
    details.update(
        landlordDisplayName="Test Landlord",
        landlordPhotoKey=None,
        landlordUserId=12345,
        houseNumber="1",
        houseNumberAddition=None,
        dutchDescription="Mooie kamer in het centrum. Geschikt voor studenten.",
        englishDescription="Nice room in the centre. Suitable for students.",
        suggestedListingResult=None,
    )
    details["postalCode"] = re.sub(r"^(\d{4}).*", r"\g<1>AB", details.get("postalCode") or "1234AB")
    details["imageList"] = (details.get("imageList") or [])[:2]
    details["thumbnailImageList"] = (details.get("thumbnailImageList") or [])[:2]
    return details


async def main() -> None:
    headers = {"User-Agent": DEFAULT_USER_AGENT, "Accept": "text/html"}
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=30) as http:
        search_url = build_search_url("utrecht")
        print(f"GET {search_url}")
        search_data = parse_next_data((await http.get(search_url)).text)
        response = search_data["props"]["pageProps"]["targetPageProps"]["findListingsResponse"]
        slim = {
            "props": {
                "pageProps": {
                    "targetPageProps": {
                        "findListingsResponse": {
                            "listings": response["listings"][:3],
                            "topAdListings": (response.get("topAdListings") or [])[:1],
                            "total": response.get("total"),
                        }
                    }
                }
            }
        }
        (FIXTURES / "search_utrecht.html").write_text(
            wrap(slim, "Huurwoningen in Utrecht | Kamernet")
        )
        print(f"wrote {FIXTURES / 'search_utrecht.html'}")

        first = response["listings"][0]
        detail_url = (
            f"https://kamernet.nl/huren/{first['citySlug']}/"
            f"{first['streetSlug']}/{first['listingId']}"
        )
        await asyncio.sleep(1.5)  # politeness
        print(f"GET {detail_url}")
        detail_data = parse_next_data((await http.get(detail_url)).text)
        details = sanitize_detail(
            detail_data["props"]["pageProps"]["targetPageProps"]["listingDetails"]
        )
        slim = {"props": {"pageProps": {"targetPageProps": {"listingDetails": details}}}}
        (FIXTURES / "detail_listing.html").write_text(wrap(slim, "Kamer te huur | Kamernet"))
        print(f"wrote {FIXTURES / 'detail_listing.html'}")
        print("\nNow update the ids/values asserted in tests/test_parser.py and run pytest.")


if __name__ == "__main__":
    asyncio.run(main())
