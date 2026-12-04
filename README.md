# NL Trip Agent

A multi-agent trip planner for Dutch cities. You describe a trip in plain language
("2 days in Leiden, love history, no museums, it might rain"), and a LangGraph workflow
researches real open data and returns a day-by-day itinerary. **Every place in the
itinerary must come from retrieved data, and this is checked by code, not by the LLM.**

> **Status: Design & harness in place, implementation in progress**
>
> This repo currently contains the design, the specification, the Claude Code harness,
> schemas, test stubs and CI. There is no working agent yet. See the roadmap below.

## Architecture (planned)

```mermaid
flowchart LR
    U["User request<br/>(natural language)"] --> P["parse_request<br/>LLM → TripRequest"]
    P --> R["research<br/>tool calls"]
    R --> T1[("Wikivoyage guides<br/>Qdrant RAG")]
    R --> T2[("OpenStreetMap<br/>places")]
    R --> T3[("Open-Meteo<br/>weather")]
    R --> PL["plan<br/>LLM → Itinerary"]
    PL --> V{"validate<br/>(code)"}
    V -- "pass" --> F["finalize"]
    V -- "fail, ≤ 2 retries" --> PL
    V -- "still failing" --> FB["fallback<br/>partial plan + warnings"]
```

Design choices:

- **Grounding check in code.** Each itinerary item cites a `place_id`, and
  `validate` rejects any ID that wasn't returned by a tool during this run.
  Hallucinated places become a test failure, not a user-facing bug.
- **Bounded replanning.** A failed validation goes back to the planner with the specific
  errors, at most twice. After that the user gets a partial plan with explicit warnings
  rather than a confident wrong answer.
- **Tool failures degrade gracefully.** If the weather API is down, the agent plans
  without weather and says so. Unsupported cities and ambiguous requests are refused or
  clarified instead of guessed.
- **Schemas at every boundary.** LLM inputs and outputs are Pydantic models
  (`src/trip_agent/models.py`), and tools sit behind small interfaces
  (`src/trip_agent/interfaces.py`) so they can be swapped for fakes in tests.
- **Evals before claims.** Quality is measured on a fixed set of trip requests
  ([`evals/README.md`](evals/README.md)). No result appears in this README until
  code in this repo produced it.

Full specification: [`specs/001-itinerary-graph.md`](specs/001-itinerary-graph.md).

## How this is built with Claude Code

This project is developed with a coding agent (Claude Code) working inside a deliberate
harness. The harness is part of the deliverable:

- **[`CLAUDE.md`](CLAUDE.md) holds the rules.** Project context, commands and hard rules
  the agent must follow: no network in tests, every LLM call through one wrapper, schemas
  at boundaries, the grounding rule, and no claims without evidence.
- **Tasks start from specs.** Work begins from a spec in [`specs/`](specs/). Each
  acceptance criterion has a matching test in [`tests/acceptance/`](tests/acceptance/),
  written first as an `xfail` stub. A task is done when its stub becomes a real, passing
  test and the `xfail` marker is removed (markers are `strict`, so an unexpectedly
  passing stub fails the build).
- **Tests and CI gate every change.** A Claude Code hook runs lint and tests after
  each file edit ([`.claude/settings.json`](.claude/settings.json)), and GitHub Actions
  runs lint and the test suite on every push and pull request
  ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). The agent's permissions deny
  `git push`. A human reviews and pushes.
- **The grounding rule applies to the agent as well as the product.** The product may
  only recommend places that exist in retrieved data. Likewise, the coding agent may only
  report features and results that exist in this repo.
- **Skills and subagents.** [`.claude/skills/implement-spec`](.claude/skills/implement-spec/SKILL.md)
  encodes the spec-to-test-to-code loop. [`.claude/agents/change-reviewer.md`](.claude/agents/change-reviewer.md)
  reviews each change against the spec and the rules before it's proposed for commit.

## Roadmap

- [x] v0 (today): design, harness, specs, test stubs, CI
- [ ] v0.1 (+1 day): LangGraph core graph with mocked tools, first tests passing
- [ ] v0.2 (+2 days): Qdrant RAG over Wikivoyage, OpenStreetMap and Open-Meteo tools, grounding check, validate/replan loop, tool-failure fallbacks, eval set of 15-20 trip requests
- [ ] v0.3 (+3 days): eval results in README, updated architecture notes
- [ ] Later: MCP server for the tools, simple UI, deployment

## Development

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Today, `pytest` runs the schema tests and reports the acceptance tests as `xfail`
(expected to fail until they're implemented).

## Data sources and licences

The agent will use only open data, with attribution:

| Source | Used for | Licence |
|---|---|---|
| [Wikivoyage](https://www.wikivoyage.org/) | City guide text for retrieval (RAG) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [OpenStreetMap](https://www.openstreetmap.org/) via the Overpass API | Places (sights, parks, cafés, museums) | [ODbL](https://opendatacommons.org/licenses/odbl/), © OpenStreetMap contributors |
| [Open-Meteo](https://open-meteo.com/) | Weather forecasts | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), free tier for non-commercial use |

Snapshots of guide and place data will be cached in the repo for reproducible tests and
evals, with the licence of each source kept alongside the data.

## Licence

The code in this repository is released under the [MIT License](LICENSE).
The data sources above keep their own licences and attribution requirements.
