from kamernet_mcp.constants import (
    ENERGY_LABELS,
    LISTING_TYPE_IDS,
    LISTING_TYPES,
    SORT_OPTIONS,
    city_slug,
    decode,
    listing_url,
)


def test_city_slug_normalizes_spaces_and_case():
    assert city_slug("Den Haag") == "den-haag"
    assert city_slug("  Utrecht ") == "utrecht"
    assert city_slug("'s-Hertogenbosch") == "'s-hertogenbosch"


def test_listing_type_ids_match_kamernet_bitmask():
    # These ids come from kamernet.nl's own search URLs; changing them breaks filters.
    assert LISTING_TYPE_IDS == {
        "room": 1,
        "apartment": 2,
        "studio": 4,
        "anti-squat": 8,
        "student-housing": 16,
    }
    for name, type_id in LISTING_TYPE_IDS.items():
        assert type_id in LISTING_TYPES, name


def test_sort_options():
    assert SORT_OPTIONS == {"newest": 1, "price_asc": 2, "price_desc": 3}


def test_energy_labels_cover_full_range():
    assert ENERGY_LABELS[1] == "A++"
    assert ENERGY_LABELS[9] == "G"
    assert len(ENERGY_LABELS) == 9


def test_decode_handles_none_and_unknown():
    assert decode(ENERGY_LABELS, None) is None
    assert decode(ENERGY_LABELS, 3) == "A"
    assert decode(ENERGY_LABELS, 99) == "unknown (99)"


def test_listing_url():
    assert (
        listing_url("utrecht", "lange-jufferstraat", 2393024)
        == "https://kamernet.nl/huren/utrecht/lange-jufferstraat/2393024"
    )


def test_max_rent_param_rounds_up_to_include_budget():
    from kamernet_mcp.constants import MAX_RENT_LADDER, max_rent_param

    assert max_rent_param(1000) == MAX_RENT_LADDER.index(1000)  # exact step
    assert max_rent_param(950) == MAX_RENT_LADDER.index(1000)  # rounds UP
    assert max_rent_param(1600) == MAX_RENT_LADDER.index(1750)
    assert max_rent_param(10_000) is None  # beyond ladder: no filter


def test_min_size_param_rounds_down_to_include_size():
    from kamernet_mcp.constants import min_size_param

    # id = ladder index + 1; ladder = [0, 6, 8, 10, 12, 14, 16, 18, 20, ...]
    assert min_size_param(18) == 8
    assert min_size_param(15) == 6  # rounds DOWN to 14 m²
    assert min_size_param(100) == 26
    assert min_size_param(500) == 26  # capped at the top of the ladder


def test_radius_param_rounds_up_to_supported_radius():
    from kamernet_mcp.constants import radius_param

    assert radius_param(1) == 2
    assert radius_param(3) == 4  # rounds up to 5 km
    assert radius_param(10) == 5
    assert radius_param(50) == 6  # capped at 20 km


def test_ladders_are_sorted():
    from kamernet_mcp.constants import MAX_RENT_LADDER, MIN_SIZE_LADDER

    assert sorted(MAX_RENT_LADDER) == MAX_RENT_LADDER
    assert sorted(MIN_SIZE_LADDER) == MIN_SIZE_LADDER
    assert MAX_RENT_LADDER[-1] == 6000
    assert MIN_SIZE_LADDER[-1] == 100
