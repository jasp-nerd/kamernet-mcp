"""Typed models for Kamernet listings, mapped from the site's Next.js payloads."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from kamernet_mcp.constants import (
    ENERGY_LABELS,
    FURNISHING,
    LISTING_TYPES,
    decode,
    listing_url,
)


class ListingSummary(BaseModel):
    """One search-result card."""

    listing_id: int
    url: str
    street: str | None = None
    city: str | None = None
    city_slug: str | None = None
    street_slug: str | None = None
    listing_type: str | None = None
    furnishing: str | None = None
    total_rent_eur: float | None = None
    utilities_included: bool | None = None
    surface_m2: float | None = None
    available_from: str | None = None
    available_until: str | None = None
    is_new: bool | None = None
    is_top_ad: bool = False
    is_react_for_free: bool | None = None
    image_url: str | None = None

    @classmethod
    def from_next_data(cls, raw: dict[str, Any], *, is_top_ad: bool = False) -> ListingSummary:
        listing_id = raw["listingId"]
        city_slug = raw.get("citySlug")
        street_slug = raw.get("streetSlug")
        return cls(
            listing_id=listing_id,
            url=listing_url(city_slug or "", street_slug or "", listing_id),
            street=raw.get("street"),
            city=raw.get("city"),
            city_slug=city_slug,
            street_slug=street_slug,
            listing_type=decode(LISTING_TYPES, raw.get("listingType")),
            furnishing=decode(FURNISHING, raw.get("furnishingId")),
            total_rent_eur=raw.get("totalRentalPrice"),
            utilities_included=raw.get("utilitiesIncluded"),
            surface_m2=raw.get("surfaceArea"),
            available_from=raw.get("availabilityStartDate"),
            available_until=raw.get("availabilityEndDate"),
            is_new=raw.get("isNewAdvert"),
            is_top_ad=is_top_ad or bool(raw.get("isTopAdvert")),
            is_react_for_free=raw.get("isReactForFree"),
            image_url=raw.get("resizedFullPreviewImageUrl") or raw.get("fullPreviewImageUrl"),
        )


class SearchResult(BaseModel):
    """One page of search results."""

    query_url: str
    total_results: int | None = None
    page: int
    listings: list[ListingSummary]
    top_ads: list[ListingSummary]

    @property
    def has_more(self) -> bool:
        if self.total_results is None:
            return len(self.listings) > 0
        return self.page * 18 < self.total_results


class Landlord(BaseModel):
    display_name: str | None = None
    member_since: str | None = None
    last_logged_on: str | None = None
    response_rate: float | None = None
    response_time: str | None = None
    bank_verified: bool | None = None
    id_verified: bool | None = None
    active_listings_count: int | None = None


class ListingDetails(BaseModel):
    """Full detail-page data for a single listing."""

    listing_id: int
    url: str
    title_en: str | None = None
    title_nl: str | None = None
    description_en: str | None = None
    description_nl: str | None = None
    street: str | None = None
    city: str | None = None
    postal_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    listing_type: str | None = None
    furnishing: str | None = None
    energy_label: str | None = None
    rent_eur: float | None = None
    total_rent_eur: float | None = None
    utilities_included: bool | None = None
    deposit_eur: float | None = None
    surface_m2: float | None = None
    num_rooms: int | None = None
    num_bedrooms: int | None = None
    available_from: str | None = None
    available_until: str | None = None
    registration_allowed: bool | None = None
    pets_allowed: bool | None = None
    smoking_allowed: bool | None = None
    # NOTE: Kamernet's data for this field is unreliable — it frequently
    # reports 1 even for whole apartments. Cross-check with surface/description.
    suitable_for_persons: int | None = None
    published_at: str | None = None
    created_at: str | None = None
    is_active: bool | None = None
    react_for_free: bool | None = None
    landlord: Landlord
    image_urls: list[str] = []

    @classmethod
    def from_next_data(cls, raw: dict[str, Any]) -> ListingDetails:
        listing_id = raw["listingId"]
        images = [
            f"https://resources.kamernet.nl/image/{img}" if isinstance(img, str) else str(img)
            for img in (raw.get("imageList") or [])
        ]
        return cls(
            listing_id=listing_id,
            url=listing_url(raw.get("citySlug") or "", raw.get("streetSlug") or "", listing_id),
            title_en=raw.get("englishTitle"),
            title_nl=raw.get("dutchTitle"),
            description_en=raw.get("englishDescription"),
            description_nl=raw.get("dutchDescription"),
            street=raw.get("computedStreetName"),
            city=raw.get("computedCityName"),
            postal_code=raw.get("postalCode"),
            latitude=raw.get("postalCodeLat"),
            longitude=raw.get("postalCodeLong"),
            listing_type=decode(LISTING_TYPES, raw.get("listingTypeId")),
            furnishing=decode(FURNISHING, raw.get("furnishingId")),
            energy_label=decode(ENERGY_LABELS, raw.get("energyId")),
            rent_eur=raw.get("rentalPrice"),
            total_rent_eur=raw.get("totalRentalPrice"),
            utilities_included=raw.get("utilitiesIncluded"),
            deposit_eur=raw.get("deposit"),
            surface_m2=raw.get("surfaceArea"),
            num_rooms=raw.get("numOfRooms"),
            num_bedrooms=raw.get("numOfBedrooms"),
            available_from=raw.get("availabilityStartDate"),
            available_until=raw.get("availabilityEndDate"),
            registration_allowed=raw.get("isRegistrationAllowed"),
            pets_allowed=raw.get("candidatePetsAllowed"),
            smoking_allowed=raw.get("candidateSmokingAllowed"),
            suitable_for_persons=raw.get("suitableForNumberOfPersons"),
            published_at=raw.get("publishDate"),
            created_at=raw.get("createDate"),
            is_active=raw.get("isActive"),
            react_for_free=raw.get("isReactForFree"),
            landlord=Landlord(
                display_name=raw.get("landlordDisplayName"),
                member_since=raw.get("landlordMemberSince"),
                last_logged_on=raw.get("landlordLastLoggedOn"),
                response_rate=raw.get("responseRate"),
                response_time=raw.get("responseTime"),
                bank_verified=raw.get("isLandlordOBPBankVerified"),
                id_verified=raw.get("isLandlordOBPIDVerified"),
                active_listings_count=raw.get("activeListingsCount"),
            ),
            image_urls=images,
        )
