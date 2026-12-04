"""Interfaces for tools and the LLM.

Real implementations (Qdrant/Wikivoyage, OpenStreetMap, Open-Meteo, Anthropic) and
test fakes will both implement these Protocols, so the graph never depends on a
concrete provider. Signatures only; no implementations yet (see README roadmap).
"""

from __future__ import annotations

from datetime import date
from typing import Protocol, TypeVar

from pydantic import BaseModel

from trip_agent.models import City, GuideChunk, LLMCallRecord, Place, WeatherDay

T = TypeVar("T", bound=BaseModel)


class ToolError(Exception):
    """Raised by a tool when it cannot answer (timeout, HTTP error, bad data)."""


class GuideSearch(Protocol):
    def search(self, city: City, query: str, k: int = 5) -> list[GuideChunk]: ...


class PlaceLookup(Protocol):
    def find(self, city: City, categories: list[str], limit: int = 30) -> list[Place]: ...


class WeatherProvider(Protocol):
    def forecast(self, city: City, start: date, days: int) -> list[WeatherDay]: ...


class StructuredLLM(Protocol):
    """Single entry point for model calls; returns a validated schema and a cost record."""

    def generate(
        self, node: str, system: str, prompt: str, schema: type[T]
    ) -> tuple[T, LLMCallRecord]: ...
