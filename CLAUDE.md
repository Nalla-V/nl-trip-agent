# CLAUDE.md: NL Trip Agent

## Project
A LangGraph multi-agent trip planner for Dutch cities (Amsterdam, Utrecht, Rotterdam,
Leiden). Natural-language request → grounded day-by-day itinerary, built from
Wikivoyage (RAG via Qdrant), OpenStreetMap places and Open-Meteo weather.
Spec: `specs/001-itinerary-graph.md`. Status and roadmap: `README.md`.

## Commands
- Install: `pip install -e ".[dev]"`
- Test: `pytest`
- Lint: `ruff check .` (fix with `ruff check --fix .`)

## Workflow (spec-first)
1. Every task starts from a spec in `specs/`. If the task has no spec, write or extend
   one first and stop for human review.
2. Each acceptance criterion (A1, A2, …) has a test in `tests/acceptance/`. Implement
   by turning one `xfail` stub into a real test, then writing the code that makes it pass.
   Remove the `xfail` marker only when the test passes for real.
3. Run `pytest` and `ruff check .` before saying a task is done. Report failures as they are.
4. Never push. Commits and pushes are done by a human after review.

## Hard rules
- **Grounding:** every `place_id` in an `Itinerary` must come from a tool result in the
  same run. This is enforced in `validate` (code), never left to the LLM.
- **No network in tests.** Tests use fakes implementing `src/trip_agent/interfaces.py`
  and cached fixtures.
- **One LLM entry point.** All model calls go through a single wrapper (planned
  `src/trip_agent/llm.py`) that logs model, tokens, latency and cost per call.
- **Schemas at boundaries.** LLM outputs are parsed into the Pydantic models in
  `src/trip_agent/models.py`. Invalid output gets retried once with the validation error
  and is then handled by the fallback path.
- **Bounded loops.** Replanning is capped (default 2). Never loop until it "looks right".
- **No fake implementations.** No placeholder logic that pretends to work. If something
  isn't built, it raises or is absent, and the README says so.
- **No unearned claims.** README results, metrics and screenshots must come from code
  and evals in this repo.
- **Open data only**, with attribution (see README). Respect Overpass and Open-Meteo usage
  policies: cache snapshots, no bulk or repeated fetching.

## Layout
- `src/trip_agent/models.py`: Pydantic schemas (request, place, guide chunk, weather, itinerary)
- `src/trip_agent/interfaces.py`: tool and LLM interfaces (Protocols)
- `specs/`: specifications with numbered acceptance criteria
- `tests/`: schema tests (`test_models.py`) and acceptance stubs (`acceptance/`)
- `evals/`: eval plan (runner arrives in v0.2)
- `.claude/`: harness (permissions, hooks, skills, subagents)
