import pytest

from kamernet_mcp.client import KamernetError, build_search_url, parse_listing_ref


def test_default_search_url():
    url = build_search_url("Utrecht")
    assert url.startswith("https://kamernet.nl/huren/huurwoningen-utrecht?")
    assert "pageNo=1" in url
    assert "searchView=1" in url
    assert "sort=1" in url


def test_filters_convert_human_units_to_kamernet_ids():
    url = build_search_url(
        "Den Haag",
        page=2,
        max_rent=900,
        min_size=15,
        radius_km=5,
        listing_types=["room", "studio"],
        sort="price_asc",
    )
    assert "huurwoningen-den-haag" in url
    # Kamernet's URL params are ladder ids, not real values (verified live):
    assert "maxRent=9" in url  # €900 = ladder index 9
    assert "minSize=6" in url  # 15 m² rounds down to 14 m² = id 6
    assert "radius=4" in url  # 5 km = id 4
    assert "pageNo=2" in url
    assert "sort=2" in url
    # Kamernet chains type ids with a leading comma: ',1,4' url-encoded
    assert "listingTypes=%2C1%2C4" in url


def test_over_ladder_budget_omits_filter():
    url = build_search_url("utrecht", max_rent=9999)
    assert "maxRent" not in url


def test_tiny_min_size_omits_filter():
    url = build_search_url("utrecht", min_size=0)
    assert "minSize" not in url


def test_preprefixed_slug_is_not_double_prefixed():
    url = build_search_url("kamers-utrecht")
    assert "/huren/kamers-utrecht?" in url
    assert "huurwoningen-kamers" not in url


def test_unknown_listing_type_raises_actionable_error():
    with pytest.raises(KamernetError, match="Valid types"):
        build_search_url("utrecht", listing_types=["castle"])


def test_unknown_sort_raises_actionable_error():
    with pytest.raises(KamernetError, match="Valid sorts"):
        build_search_url("utrecht", sort="cheapest")


@pytest.mark.parametrize(
    "ref",
    [
        "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024",
        "https://kamernet.nl/en/for-rent/utrecht/lange-jufferstraat/2393024",
        "kamernet.nl/huren/utrecht/lange-jufferstraat/2393024?utm=x",
    ],
)
def test_parse_listing_ref_accepts_url_variants(ref):
    assert parse_listing_ref(ref) == ("utrecht", "lange-jufferstraat", 2393024)


@pytest.mark.parametrize("ref", ["2393024", "https://kamernet.nl/huren/utrecht", "not a url"])
def test_parse_listing_ref_rejects_incomplete_refs(ref):
    assert parse_listing_ref(ref) is None
