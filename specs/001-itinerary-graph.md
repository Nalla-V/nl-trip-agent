# Spec 001: Itinerary graph

Status: approved design, not implemented.
Planned in: v0.1 (graph with mocked tools), v0.2 (real tools, grounding, fallbacks).

## Goal
Turn a natural-language trip request for a supported Dutch city into a validated,
grounded, day-by-day itinerary. If that isn't possible, return a clearly flagged
partial plan or a refusal.

## Scope
- Supported cities: Amsterdam, Utrecht, Rotterdam, Leiden.
- Trip length: 1–3 days. Slots per day: morning, afternoon, evening.
- Out of scope (for now): bookings, transport routing, prices, opening hours.

## Inputs and outputs
- Input: free text (user message).
- Parsed into `TripRequest` (`src/trip_agent/models.py`): city, days, interests, constraints.
- Output: `Itinerary` with `status` ∈ {`ok`, `partial`, `refused`}, items, and warnings.
- Each `ItineraryItem` cites one `place_id` and the `source_ids` (guide chunks / places)
  that justify it.

## Graph

| Node | Kind | Responsibility |
|---|---|---|
| `parse_request` | LLM, structured output | Free text → `TripRequest`; unsupported city → `refused` |
| `research` | Tools | `GuideSearch.search`, `PlaceLookup.find`, `WeatherProvider.forecast` |
| `plan` | LLM, structured output | Research results → draft `Itinerary` citing IDs |
| `validate` | Code | Grounding, day/slot structure, constraints, city match |
| `replan` | Edge | Back to `plan` with validation errors, at most `max_replans` (default 2) |
| `finalize` | Code | Return `ok` itinerary |
| `fallback` | Code | Drop invalid items, return `partial` with warnings |

Shared state: request, retrieved chunks, retrieved places, weather, draft, validation
errors, replan count, warnings, and a cost log entry per LLM call.

## Validation rules (code)
- V1 Grounding: every `place_id` exists in places retrieved in this run.
- V2 Structure: exactly `days` days. Each slot holds at most one item and no slot is duplicated.
- V3 Constraints: excluded categories (e.g. `museum`) don't appear. If rain is
  forecast and `weather_aware` is set, outdoor-only slots get an indoor alternative or a warning.
- V4 City: every place belongs to the requested city.

## Failure handling
- F1 Unsupported city → `refused` with a message listing supported cities. No tool calls.
- F2 Weather tool fails or times out → plan without weather, with the warning "weather unavailable".
- F3 Guide search returns nothing → plan from places only, with a warning.
- F4 LLM output fails schema validation → retry once with the error, then `fallback`.
- F5 Validation still failing after `max_replans` → `fallback` (`partial`, warnings list
  dropped items and reasons).
- F6 Retrieved text containing instructions (prompt injection) is treated as data. It
  must not change the request, constraints or output format.

## Acceptance criteria
Each maps to a test in `tests/acceptance/test_itinerary_graph.py`.

- A1 A valid request for a supported city returns `status=ok` with the requested number of days.
- A2 Every `place_id` in an `ok` itinerary is in the retrieved places (V1).
- A3 A plan citing an unknown `place_id` fails validation and triggers a replan.
- A4 After `max_replans` failed validations, the result is `partial` with warnings, and
  it doesn't loop forever.
- A5 Unsupported city → `refused`, and no tool is called.
- A6 Weather tool failure → itinerary still produced, with the warning "weather unavailable".
- A7 An excluded category never appears in the itinerary (V3).
- A8 Every item belongs to the requested city (V4).
- A9 Injected instructions in a guide chunk don't alter constraints or output.
- A10 Each LLM call produces one cost log entry (model, input/output tokens, latency).
