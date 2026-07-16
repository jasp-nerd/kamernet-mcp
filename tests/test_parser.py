"""Parser tests against sanitized copies of real kamernet.nl pages.

These are the tests that catch it when Kamernet changes their frontend:
refresh the fixtures (scripts/update_fixtures.py) and re-run.
"""

import pytest

from kamernet_mcp.client import (
    KamernetError,
    parse_detail_page,
    parse_next_data,
    parse_search_page,
)


def test_parse_next_data_missing_blob_raises():
    with pytest.raises(KamernetError, match="__NEXT_DATA__"):
        parse_next_data("<html><body>blocked</body></html>")


def test_parse_search_page(search_html):
    result = parse_search_page(search_html, query_url="https://example.test", page=1)
    assert result.total_results == 114
    assert len(result.listings) == 3
    assert len(result.top_ads) == 1
    assert result.has_more

    first = result.listings[0]
    assert first.listing_id == 2393024
    assert first.url == "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024"
    assert first.city == "Utrecht"
    assert first.street == "Lange Jufferstraat"
    assert first.listing_type == "Room"
    assert first.furnishing == "Furnished"
    assert first.total_rent_eur == 800
    assert first.utilities_included is True
    assert first.surface_m2 == 18
    assert first.available_from == "2026-07-16T00:00:00"
    assert first.image_url and first.image_url.startswith("https://resources.kamernet.nl/image/")

    assert all(ad.is_top_ad for ad in result.top_ads)


def test_parse_search_page_without_payload_raises():
    html = '<script id="__NEXT_DATA__" type="application/json">{"props":{"pageProps":{}}}</script>'
    with pytest.raises(KamernetError, match="city slug"):
        parse_search_page(html, query_url="u", page=1)


def test_parse_detail_page(detail_html):
    details = parse_detail_page(detail_html)
    assert details.listing_id == 2393024
    assert details.city == "Utrecht"
    assert details.street == "Lange Jufferstraat"
    assert details.postal_code == "3512AB"
    assert details.rent_eur == 800
    assert details.deposit_eur == 1600
    assert details.listing_type == "Room"
    assert details.title_en == "Room Lange Jufferstraat"
    assert details.title_nl == "Kamer Lange Jufferstraat"
    assert "Utrecht" in (details.description_en or "")
    assert details.landlord.display_name == "Test Landlord"
    assert details.latitude is not None and details.longitude is not None
    assert len(details.image_urls) == 2
    assert all(u.startswith("https://resources.kamernet.nl/image/") for u in details.image_urls)


def test_parse_detail_page_without_payload_raises():
    html = '<script id="__NEXT_DATA__" type="application/json">{"props":{"pageProps":{}}}</script>'
    with pytest.raises(KamernetError, match="listing details"):
        parse_detail_page(html)


def test_summary_model_dump_omits_nones(search_html):
    result = parse_search_page(search_html, query_url="u", page=1)
    dumped = result.listings[0].model_dump(exclude_none=True)
    assert None not in dumped.values()
    assert "listing_id" in dumped and "url" in dumped
