"""Pydantic schemas shared by the graph, the tools and the LLM structured outputs.

See specs/001-itinerary-graph.md.
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class City(StrEnum):
    AMSTERDAM = "amsterdam"
    UTRECHT = "utrecht"
    ROTTERDAM = "rotterdam"
    LEIDEN = "leiden"


class Slot(StrEnum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"


class Status(StrEnum):
    OK = "ok"
    PARTIAL = "partial"
    REFUSED = "refused"


class TripRequest(BaseModel):
    """Structured form of the user's request (output of `parse_request`)."""

    city: City
    days: int = Field(ge=1, le=3)
    interests: list[str] = Field(default_factory=list)
    excluded_categories: list[str] = Field(default_factory=list)
    weather_aware: bool = True
    start_date: date | None = None


class Place(BaseModel):
    """A point of interest from OpenStreetMap."""

    place_id: str = Field(pattern=r"^osm:(node|way|relation)/\d+$")
    name: str
    category: str
    city: City
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class GuideChunk(BaseModel):
    """A retrieved passage of a Wikivoyage city guide."""

    chunk_id: str
    city: City
    section: str
    text: str
    source_url: str


class WeatherDay(BaseModel):
    day: date
    precipitation_probability: int = Field(ge=0, le=100)
    temp_max_c: float


class ItineraryItem(BaseModel):
    day: int = Field(ge=1)
    slot: Slot
    place_id: str
    reason: str
    source_ids: list[str] = Field(default_factory=list)


class Itinerary(BaseModel):
    """Final output of the graph."""

    status: Status
    city: City | None = None
    days: int = Field(default=0, ge=0, le=3)
    items: list[ItineraryItem] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_consistency(self) -> Itinerary:
        if self.status is Status.REFUSED and self.items:
            raise ValueError("a refused itinerary must not contain items")
        if self.status is not Status.REFUSED and self.city is None:
            raise ValueError("an ok/partial itinerary must name its city")
        for item in self.items:
            if item.day > self.days:
                raise ValueError(f"item on day {item.day} exceeds trip length {self.days}")
        slots = [(item.day, item.slot) for item in self.items]
        if len(slots) != len(set(slots)):
            raise ValueError("duplicate (day, slot) in itinerary")
        return self


class LLMCallRecord(BaseModel):
    """One entry in the per-run cost log (spec A10)."""

    node: str
    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    latency_ms: float = Field(ge=0)
