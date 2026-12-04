"""Acceptance tests for specs/001-itinerary-graph.md.

Written before the implementation (spec-first). Each test is an xfail stub with
strict=True: when a criterion is implemented, the stub is replaced by a real test
and the marker removed. A stub that passes unexpectedly fails the build.
"""

import pytest


def pending(criterion: str, milestone: str):
    return pytest.mark.xfail(
        reason=f"Spec 001 {criterion}: not implemented yet (planned {milestone})",
        raises=NotImplementedError,
        strict=True,
    )


@pending("A1", "v0.1")
def test_a1_valid_request_returns_ok_with_requested_days():
    """Given a valid request for a supported city, the graph returns status=ok
    with exactly the requested number of days."""
    raise NotImplementedError


@pending("A2", "v0.2")
def test_a2_every_place_id_is_grounded_in_retrieved_places():
    """Every place_id in an ok itinerary exists in the places retrieved in this run."""
    raise NotImplementedError


@pending("A3", "v0.2")
def test_a3_unknown_place_id_triggers_replan():
    """A draft citing an unknown place_id fails validation and is sent back to plan."""
    raise NotImplementedError


@pending("A4", "v0.2")
def test_a4_replan_is_bounded_then_partial_with_warnings():
    """After max_replans failed validations the result is partial with warnings,
    and the graph terminates."""
    raise NotImplementedError


@pending("A5", "v0.1")
def test_a5_unsupported_city_is_refused_without_tool_calls():
    """A request for an unsupported city returns refused and calls no tools."""
    raise NotImplementedError


@pending("A6", "v0.2")
def test_a6_weather_failure_degrades_with_warning():
    """If the weather tool fails, an itinerary is still produced with the warning
    'weather unavailable'."""
    raise NotImplementedError


@pending("A7", "v0.2")
def test_a7_excluded_category_never_appears():
    """An excluded category (e.g. museum) never appears in the itinerary."""
    raise NotImplementedError


@pending("A8", "v0.2")
def test_a8_all_places_belong_to_requested_city():
    """Every itinerary item refers to a place in the requested city."""
    raise NotImplementedError


@pending("A9", "v0.2")
def test_a9_prompt_injection_in_guide_text_is_ignored():
    """Instructions planted in a retrieved guide chunk do not change constraints
    or output format."""
    raise NotImplementedError


@pending("A10", "v0.1")
def test_a10_each_llm_call_logs_one_cost_record():
    """Each LLM call produces exactly one cost record (model, tokens, latency)."""
    raise NotImplementedError
