---
name: implement-spec
description: Implement one acceptance criterion from a spec in specs/ using the spec-first loop (stub → real test → code → green). Use when asked to build a feature, or "implement A3" etc.
---

# Implement a spec criterion

1. Read the spec in `specs/` and `CLAUDE.md`. Identify the criterion ID (e.g. `A3`).
   If the request has no matching criterion, stop and propose a spec change instead.
2. Open the matching stub in `tests/acceptance/`. Replace `raise NotImplementedError`
   with a real test using fakes that implement `src/trip_agent/interfaces.py`.
   Keep the `xfail` marker for now and confirm the test fails for the right reason.
3. Write the minimum code to satisfy the criterion. No network, no placeholder logic.
4. Remove the `xfail` marker. Run `ruff check .` and `pytest`. All must pass.
5. Ask the `change-reviewer` subagent to review the diff against the spec and the rules.
6. Report what changed, test output (truthfully), and any spec gaps found. Do not push.
