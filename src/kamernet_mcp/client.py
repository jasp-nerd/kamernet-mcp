"""HTTP client for kamernet.nl public pages.

Data comes from the `__NEXT_DATA__` JSON blob embedded in every page of
Kamernet's Next.js frontend — never from CSS selectors (which churn on every
deploy) and never from robots.txt-disallowed API endpoints.
"""

from __future__ import annotations

import asyncio
import json
import re
import time
from typing import Any
from urllib.parse import urlencode

import httpx

from kamernet_mcp.config import get_settings
from kamernet_mcp.constants import (
    BASE_URL,
    LISTING_TYPE_IDS,
    SORT_OPTIONS,
    city_slug,
    max_rent_param,
    min_size_param,
    radius_param,
)
from kamernet_mcp.models import ListingDetails, ListingSummary, SearchResult

_NEXT_DATA_RE = re.compile(
    r'<script id="__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>',
    re.DOTALL,
)

# Kamernet's own city landing pages use a 'huurwoningen-' prefix for the
# all-types search; a bare city slug also works and is what detail URLs use.
_LISTING_URL_RE = re.compile(r"kamernet\.nl/(?:huren|en/for-rent)/([^/]+)/([^/]+)/(\d+)")


class KamernetError(Exception):
    """Raised when kamernet.nl returns an unusable response."""


def build_search_url(
    city: str,
    *,
    page: int = 1,
    max_rent: int | None = None,
    min_size: int | None = None,
    radius_km: int | None = None,
    listing_types: list[str] | None = None,
    sort: str = "newest",
) -> str:
    """Build a public search URL.

    Callers pass human units (euros, m², km); this converts them to the ladder
    ids Kamernet's frontend expects. Rent rounds up and size rounds down to the
    nearest ladder step, so listings matching the caller's criteria are never
    excluded.
    """
    slug = city_slug(city)
    if not slug.startswith(("huurwoningen-", "kamers-")):
        slug = f"huurwoningen-{slug}"
    params: dict[str, Any] = {"pageNo": page, "searchView": 1}
    if radius_km is not None:
        params["radius"] = radius_param(radius_km)
    if min_size is not None:
        size_id = min_size_param(min_size)
        if size_id is not None and size_id > 1:  # id 1 = 0 m² = no filter
            params["minSize"] = size_id
    if max_rent is not None:
        rent_index = max_rent_param(max_rent)
        if rent_index is not None:
            params["maxRent"] = rent_index
    if listing_types:
        ids = []
        for lt in listing_types:
            key = lt.strip().lower().replace("_", "-").replace(" ", "-")
            if key not in LISTING_TYPE_IDS:
                valid = ", ".join(sorted(LISTING_TYPE_IDS))
                raise KamernetError(f"Unknown listing type {lt!r}. Valid types: {valid}")
            ids.append(LISTING_TYPE_IDS[key])
        params["listingTypes"] = "," + ",".join(str(i) for i in sorted(ids))
    if sort not in SORT_OPTIONS:
        valid = ", ".join(SORT_OPTIONS)
        raise KamernetError(f"Unknown sort {sort!r}. Valid sorts: {valid}")
    params["sort"] = SORT_OPTIONS[sort]
    return f"{BASE_URL}/huren/{slug}?{urlencode(params)}"


def parse_next_data(html: str) -> dict[str, Any]:
    """Extract and decode the __NEXT_DATA__ JSON blob from a Kamernet page."""
    match = _NEXT_DATA_RE.search(html)
    if not match:
        raise KamernetError(
            "Could not find __NEXT_DATA__ on the page. Kamernet may have changed "
            "their frontend, or the request was blocked. Please report this at "
            "https://github.com/jasp-nerd/kamernet-mcp/issues"
        )
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive
        raise KamernetError(f"Failed to decode __NEXT_DATA__ JSON: {exc}") from exc


def parse_search_page(html: str, *, query_url: str, page: int) -> SearchResult:
    data = parse_next_data(html)
    target = data.get("props", {}).get("pageProps", {}).get("targetPageProps") or {}
    response = target.get("findListingsResponse")
    if response is None:
        raise KamernetError(
            "Page contained no search results payload. Check that the city slug is "
            "valid (e.g. 'utrecht', 'amsterdam', 'den-haag')."
        )
    listings = [ListingSummary.from_next_data(item) for item in (response.get("listings") or [])]
    top_ads = [
        ListingSummary.from_next_data(item, is_top_ad=True)
        for item in (response.get("topAdListings") or [])
    ]
    return SearchResult(
        query_url=query_url,
        total_results=response.get("total"),
        page=page,
        listings=listings,
        top_ads=top_ads,
    )


def parse_detail_page(html: str) -> ListingDetails:
    data = parse_next_data(html)
    target = data.get("props", {}).get("pageProps", {}).get("targetPageProps") or {}
    details = target.get("listingDetails")
    if not details:
        raise KamernetError(
            "Page contained no listing details. The listing may have been removed, "
            "or the URL is not a listing detail page."
        )
    return ListingDetails.from_next_data(details)


def parse_listing_ref(ref: str) -> tuple[str, str, int] | None:
    """Parse a full listing URL into (city_slug, street_slug, listing_id)."""
    match = _LISTING_URL_RE.search(ref)
    if not match:
        return None
    return match.group(1), match.group(2), int(match.group(3))


class KamernetClient:
    """Polite async client for kamernet.nl public pages."""

    def __init__(self, http: httpx.AsyncClient | None = None) -> None:
        settings = get_settings()
        self._delay = max(settings.request_delay, 1.0)
        self._last_request = 0.0
        self._lock = asyncio.Lock()
        self._http = http or httpx.AsyncClient(
            headers={
                "User-Agent": settings.user_agent,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.7,nl;q=0.5",
            },
            timeout=settings.timeout,
            follow_redirects=True,
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _get(self, url: str) -> str:
        # Serialize requests and enforce a minimum inter-request delay so an
        # agent calling tools in a loop cannot hammer kamernet.nl.
        async with self._lock:
            wait = self._delay - (time.monotonic() - self._last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            try:
                response = await self._http.get(url)
            finally:
                self._last_request = time.monotonic()
        if response.status_code == 404:
            raise KamernetError(f"Page not found (404): {url}")
        if response.status_code in (403, 429):
            raise KamernetError(
                f"Kamernet blocked the request (HTTP {response.status_code}). "
                "Slow down and try again later."
            )
        response.raise_for_status()
        return response.text

    async def search(
        self,
        city: str,
        *,
        page: int = 1,
        max_rent: int | None = None,
        min_size: int | None = None,
        radius_km: int | None = None,
        listing_types: list[str] | None = None,
        sort: str = "newest",
    ) -> SearchResult:
        url = build_search_url(
            city,
            page=page,
            max_rent=max_rent,
            min_size=min_size,
            radius_km=radius_km,
            listing_types=listing_types,
            sort=sort,
        )
        html = await self._get(url)
        return parse_search_page(html, query_url=url, page=page)

    async def get_details(
        self, city_slug_: str, street_slug: str, listing_id: int
    ) -> ListingDetails:
        url = f"{BASE_URL}/huren/{city_slug_}/{street_slug}/{listing_id}"
        html = await self._get(url)
        return parse_detail_page(html)

    async def get_details_by_ref(self, ref: str) -> ListingDetails:
        parsed = parse_listing_ref(ref)
        if parsed is None:
            raise KamernetError(
                "Could not parse listing reference. Pass a full listing URL like "
                "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024, or "
                "provide city_slug and street_slug along with the numeric id."
            )
        return await self.get_details(*parsed)
