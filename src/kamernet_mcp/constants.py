"""Kamernet enum mappings and URL constants.

Values were reverse-engineered from kamernet.nl's public Next.js payloads and
cross-checked against several open-source Kamernet clients. The HTML search URL
accepts real-world units (euros, m², km) directly.
"""

from __future__ import annotations

BASE_URL = "https://kamernet.nl"
IMAGE_BASE_URL = "https://resources.kamernet.nl/image"

LISTING_TYPES: dict[int, str] = {
    1: "Room",
    2: "Apartment",
    4: "Studio",
    8: "Anti-squat",
    16: "Student housing",
}

# Reverse lookup used by the search tool's human-friendly filter names.
LISTING_TYPE_IDS: dict[str, int] = {
    "room": 1,
    "apartment": 2,
    "studio": 4,
    "anti-squat": 8,
    "student-housing": 16,
}

SORT_OPTIONS: dict[str, int] = {
    "newest": 1,
    "price_asc": 2,
    "price_desc": 3,
}

FURNISHING: dict[int, str] = {
    1: "Unfurnished",
    2: "Unfurnished",
    3: "Semi-furnished",
    4: "Furnished",
}

ENERGY_LABELS: dict[int, str] = {
    1: "A++",
    2: "A+",
    3: "A",
    4: "B",
    5: "C",
    6: "D",
    7: "E",
    8: "F",
    9: "G",
}

GENDER: dict[int, str] = {
    0: "Not important",
    1: "Male",
    2: "Female",
    3: "Mixed",
}


# Kamernet's URL params for rent/size/radius are ids into fixed ladders, not
# real-world values (verified against the live site, July 2026). Passing raw
# euros/m²/km silently disables the filter.
MAX_RENT_LADDER: list[int] = [
    *range(0, 1600, 100),  # 0..1500
    1750,
    *range(2000, 6250, 250),  # 2000..6000
]
MIN_SIZE_LADDER: list[int] = [0, 6, *range(8, 42, 2), 45, 50, 60, 70, 80, 90, 100]
RADIUS_KM_TO_ID: dict[int, int] = {0: 1, 1: 2, 2: 3, 5: 4, 10: 5, 20: 6}


def max_rent_param(euros: int) -> int | None:
    """euros → maxRent ladder index; rounds UP so no affordable listing is excluded.

    Returns None when the budget exceeds the ladder (no filtering needed).
    """
    for index, step in enumerate(MAX_RENT_LADDER):
        if step >= euros:
            return index
    return None


def min_size_param(m2: int) -> int | None:
    """m² → minSize id (ladder index + 1); rounds DOWN so no matching listing is excluded."""
    candidates = [i for i, step in enumerate(MIN_SIZE_LADDER) if step <= m2]
    if not candidates:
        return None
    return candidates[-1] + 1


def radius_param(km: int) -> int:
    """km → radius id; rounds UP to the nearest radius Kamernet supports (max 20 km)."""
    for supported in sorted(RADIUS_KM_TO_ID):
        if supported >= km:
            return RADIUS_KM_TO_ID[supported]
    return RADIUS_KM_TO_ID[20]


def city_slug(city: str) -> str:
    """Normalize a city name to Kamernet's URL slug ('Den Haag' -> 'den-haag')."""
    return city.strip().lower().replace(" ", "-")


def listing_url(city_slug_: str, street_slug: str, listing_id: int) -> str:
    return f"{BASE_URL}/huren/{city_slug_}/{street_slug}/{listing_id}"


def decode(mapping: dict[int, str], value: int | None) -> str | None:
    if value is None:
        return None
    return mapping.get(value, f"unknown ({value})")
