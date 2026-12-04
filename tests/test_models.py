"""Tests for the Pydantic schemas (these run for real today)."""

import pytest
from pydantic import ValidationError

from trip_agent.models import (
    City,
    Itinerary,
    ItineraryItem,
    Place,
    Slot,
    Status,
    TripRequest,
)


def test_trip_request_accepts_supported_city():
    req = TripRequest(city="leiden", days=2, interests=["history"])
    assert req.city is City.LEIDEN


def test_trip_request_rejects_unsupported_city():
    with pytest.raises(ValidationError):
        TripRequest(city="paris", days=2)


@pytest.mark.parametrize("days", [0, 4])
def test_trip_request_days_bounded(days):
    with pytest.raises(ValidationError):
        TripRequest(city="utrecht", days=days)


def test_place_id_must_be_osm_reference():
    Place(place_id="osm:node/123", name="X", category="park", city="utrecht", lat=52.09, lon=5.12)
    with pytest.raises(ValidationError):
        Place(place_id="made-up-place", name="X", category="park", city="utrecht", lat=0, lon=0)


def _item(day: int, slot: Slot) -> ItineraryItem:
    return ItineraryItem(day=day, slot=slot, place_id="osm:node/1", reason="r")


def test_refused_itinerary_cannot_have_items():
    with pytest.raises(ValidationError):
        Itinerary(status=Status.REFUSED, items=[_item(1, Slot.MORNING)])


def test_itinerary_item_cannot_exceed_trip_length():
    with pytest.raises(ValidationError):
        Itinerary(status=Status.OK, city="leiden", days=1, items=[_item(2, Slot.MORNING)])


def test_itinerary_rejects_duplicate_slots():
    with pytest.raises(ValidationError):
        Itinerary(
            status=Status.OK,
            city="leiden",
            days=1,
            items=[_item(1, Slot.MORNING), _item(1, Slot.MORNING)],
        )
