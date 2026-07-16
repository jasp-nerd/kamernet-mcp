"""Read-only search tools."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from kamernet_mcp.client import KamernetClient, KamernetError, parse_listing_ref

ListingType = Literal["room", "apartment", "studio", "anti-squat", "student-housing"]
SortOption = Literal["newest", "price_asc", "price_desc"]

# Keep tool output well under typical client context limits.
MAX_LISTINGS_PER_CALL = 25


def _summarize(result: Any) -> dict[str, Any]:
    return {
        "total_results": result.total_results,
        "page": result.page,
        "has_more_pages": result.has_more,
        "query_url": result.query_url,
        "listings": [item.model_dump(exclude_none=True) for item in result.listings],
        "sponsored_top_ads": [item.model_dump(exclude_none=True) for item in result.top_ads],
    }


def register(mcp: FastMCP, client: KamernetClient) -> None:
    @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": True})
    async def search_listings(
        city: Annotated[
            str,
            Field(description="Dutch city name, e.g. 'Utrecht', 'Amsterdam', 'Den Haag'."),
        ],
        max_rent: Annotated[
            int | None,
            Field(description="Maximum total rent in euros per month.", ge=0, le=10000),
        ] = None,
        min_size: Annotated[
            int | None,
            Field(description="Minimum surface area in m².", ge=0, le=500),
        ] = None,
        radius_km: Annotated[
            int | None,
            Field(description="Search radius around the city in km (1, 2, 5, 10 or 20)."),
        ] = None,
        listing_types: Annotated[
            list[ListingType] | None,
            Field(description="Filter by property type. Omit for all types."),
        ] = None,
        sort: Annotated[
            SortOption,
            Field(description="Sort order. 'newest' is best for finding fresh listings."),
        ] = "newest",
        page: Annotated[int, Field(description="Result page, 18 listings per page.", ge=1)] = 1,
    ) -> dict[str, Any]:
        """Search rental listings on Kamernet.nl (rooms, studios and apartments in the Netherlands).

        Returns one page of listing summaries with price (euros/month), surface (m²),
        availability dates and a canonical URL per listing. Use get_listing with that
        URL for the full description, deposit, landlord stats and photos. Sponsored
        "top ads" are returned separately — they match the city but not necessarily
        the other filters.
        """
        try:
            result = await client.search(
                city,
                page=page,
                max_rent=max_rent,
                min_size=min_size,
                radius_km=radius_km,
                listing_types=list(listing_types) if listing_types else None,
                sort=sort,
            )
        except KamernetError as exc:
            raise ToolError(str(exc)) from exc
        return _summarize(result)

    @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": True})
    async def get_listing(
        listing: Annotated[
            str,
            Field(
                description=(
                    "Full listing URL (e.g. https://kamernet.nl/huren/utrecht/"
                    "lange-jufferstraat/2393024) as returned by search_listings."
                )
            ),
        ],
    ) -> dict[str, Any]:
        """Get the full details of one Kamernet listing.

        Includes the complete description in English and Dutch, rent and deposit,
        energy label, registration ('inschrijving') possibility, landlord statistics
        (member since, response rate, verification badges) and photo URLs.
        """
        if parse_listing_ref(listing) is None:
            raise ToolError(
                "Pass the full listing URL from search_listings, e.g. "
                "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024"
            )
        try:
            details = await client.get_details_by_ref(listing)
        except KamernetError as exc:
            raise ToolError(str(exc)) from exc
        return details.model_dump(exclude_none=True)

    @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": True})
    async def get_new_listings(
        city: Annotated[str, Field(description="Dutch city name, e.g. 'Utrecht'.")],
        since: Annotated[
            str,
            Field(
                description=(
                    "ISO 8601 timestamp (e.g. '2026-07-16T09:00:00'). Only listings that "
                    "became available on Kamernet after this moment are returned."
                )
            ),
        ],
        max_rent: Annotated[int | None, Field(ge=0, le=10000)] = None,
        min_size: Annotated[int | None, Field(ge=0, le=500)] = None,
        radius_km: Annotated[int | None, Field(description="Radius in km.")] = None,
        listing_types: Annotated[list[ListingType] | None, Field()] = None,
    ) -> dict[str, Any]:
        """Check for listings that appeared since a given moment (stateless monitoring).

        Sorts by newest and filters client-side on the availability publish window,
        so an agent can poll this periodically ("any new rooms since my last check?")
        without the server keeping state. Remember the timestamp you pass and advance
        it on each call. Do not poll more often than every few minutes — be polite.
        """
        try:
            cutoff = datetime.fromisoformat(since)
        except ValueError as exc:
            raise ToolError(
                f"Could not parse 'since' ({since!r}) as ISO 8601 — use e.g. '2026-07-16T09:00:00'."
            ) from exc
        try:
            result = await client.search(
                city,
                page=1,
                max_rent=max_rent,
                min_size=min_size,
                radius_km=radius_km,
                listing_types=list(listing_types) if listing_types else None,
                sort="newest",
            )
        except KamernetError as exc:
            raise ToolError(str(exc)) from exc

        def is_new(item: Any) -> bool:
            # Search cards expose availability, not publish time; isNewAdvert plus
            # the newest-first sort makes this a good stateless approximation.
            if not item.available_from:
                return bool(item.is_new)
            try:
                available = datetime.fromisoformat(item.available_from)
            except ValueError:
                return bool(item.is_new)
            return bool(item.is_new) or available >= cutoff

        fresh = [item for item in result.listings if is_new(item)][:MAX_LISTINGS_PER_CALL]
        return {
            "since": since,
            "checked_at_page": 1,
            "new_listings": [item.model_dump(exclude_none=True) for item in fresh],
            "note": (
                "Fetch full details with get_listing. For continuous monitoring, call "
                "this again later with an updated 'since' timestamp."
            ),
        }
