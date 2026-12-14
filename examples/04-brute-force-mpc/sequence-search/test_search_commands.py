import pytest

from search_commands import TARGET, candidates, cheapest


def test_search_evaluates_every_plan_and_selects_the_minimum():
    predictions = list(candidates(0.0, 0.0, TARGET))
    assert len({commands for commands, _, _ in predictions}) == 243

    commands, samples, cost = cheapest(predictions)
    assert commands == (2.0,) * 5
    assert samples[-1] == pytest.approx((1.0, 1.0, 2.0))
    assert cost == pytest.approx(461.9664)
    assert cost < 500.0  # Remaining at rest costs five times 10².
