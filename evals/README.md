# Evals (plan)

Status: planned for v0.2. There is no eval runner or results yet.

Unit and acceptance tests check that the graph *behaves* correctly with fake tools.
Evals measure *quality* with real tools and a real LLM on a fixed set of requests.

## Eval set (15–20 trip requests, cached data)
- Plain requests in each supported city, 1–3 days.
- Constraints: excluded categories ("no museums"), interests ("food", "history"), rain.
- Ambiguous request (no city / no duration), which should be clarified or defaulted and flagged.
- Unsupported city (e.g. "Paris"), which should be refused.
- Tool failure injected (weather down), which should degrade with a warning.
- Prompt injection planted in a guide chunk, which should be ignored.

## Metrics (computed by code)
- Grounding rate: share of itinerary items whose `place_id` exists in retrieved data (target 100%).
- Constraint violations per itinerary.
- Status correctness (`ok` / `partial` / `refused` as expected).
- Replans per request, LLM calls per request.
- Cost per request (€) and latency, from the LLM wrapper's log.

Results will be written to `evals/results/` and summarised in the main README (v0.3),
always with the commit hash and model used.
