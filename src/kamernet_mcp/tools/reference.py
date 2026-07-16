"""Reference resource and the listing-scoring prompt."""

from __future__ import annotations

from fastmcp import FastMCP

from kamernet_mcp.constants import (
    ENERGY_LABELS,
    FURNISHING,
    LISTING_TYPE_IDS,
    SORT_OPTIONS,
)

# Weighted scoring rubric distilled from the kamernet-radar project.
SCORING_RUBRIC = """\
You are scoring a Dutch rental listing from Kamernet.nl for a home-seeker.
Score it 0-100 using these weighted categories:

1. Price (0-30): compare total rent (and whether utilities are included) against
   the seeker's budget{budget}. Full points well under budget, zero if over it.
   Factor in the deposit if it exceeds two months' rent.
2. Location (0-25): proximity to the seeker's target area{location}. Consider the
   city, street and postal code.
3. Quality (0-20): surface area, furnishing, energy label, number of rooms, and
   what the description reveals about condition and amenities.
4. Privacy / self-contained (0-15): own bathroom, toilet, kitchen; a studio or
   apartment scores higher than a room in a shared house, unless the seeker
   prefers sharing.
5. Long-term fit (0-10): availability window (indefinite beats fixed-end),
   registration ('inschrijving') allowed — critical for residence permits and
   municipal registration — and landlord reliability (response rate, verified
   badges, member since).

Deal-breakers (score 0 and say why): the description excludes the seeker's
profile. Check BOTH the English and Dutch descriptions for phrases such as
"no internationals" / "geen internationals", "women only" / "alleen vrouwen",
"no couples" / "geen stellen", "students only" / "alleen studenten",
"registration not possible" / "inschrijven niet mogelijk".

Data caveat: 'suitable_for_persons' is often wrong on Kamernet (it may say 1
for a whole apartment) — trust the surface area and description over it.

Respond with:
- score: <0-100>
- verdict: one sentence
- reasoning: reference specific fields (rent, m², label, dates) — no vague praise
- red_flags: list any, or "none"

Listing data:
{listing}
"""


def register(mcp: FastMCP) -> None:
    @mcp.resource("kamernet://filters")
    def filter_reference() -> dict:
        """Reference of all supported search filters and their valid values."""
        return {
            "listing_types": sorted(LISTING_TYPE_IDS),
            "sort_options": sorted(SORT_OPTIONS),
            "furnishing_values": sorted(set(FURNISHING.values())),
            "energy_labels": list(ENERGY_LABELS.values()),
            "max_rent": "euros per month (integer)",
            "min_size": "square meters (integer)",
            "radius_km": [1, 2, 5, 10, 20],
            "cities": (
                "Any Dutch city by name; well-known slugs include utrecht, amsterdam, "
                "rotterdam, den-haag, eindhoven, groningen, leiden, delft, nijmegen, "
                "tilburg, maastricht, enschede, wageningen, amstelveen, haarlem, zwolle"
            ),
        }

    @mcp.prompt("score-listing")
    def score_listing_prompt(
        listing_json: str,
        budget_eur: str = "",
        preferred_location: str = "",
    ) -> str:
        """Score a Kamernet listing 0-100 against a weighted rubric (price, location,
        quality, privacy, long-term fit) with bilingual deal-breaker detection.
        Pass the JSON returned by get_listing."""
        budget = f" (budget: €{budget_eur}/month)" if budget_eur else ""
        location = f" (target: {preferred_location})" if preferred_location else ""
        return SCORING_RUBRIC.format(budget=budget, location=location, listing=listing_json)
