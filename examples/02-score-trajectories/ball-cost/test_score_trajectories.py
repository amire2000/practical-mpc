import pytest

from score_trajectories import TARGET, predict, trajectory_cost


def test_cost_skips_initial_state_and_squares_signed_errors():
    samples = [(0.0, 0.0, 2.0), (0.2, 0.5, -2.0), (0.4, 2.5, 0.0)]
    assert trajectory_cost(samples, 1.5, 0.5) == (2.0, 2.0)


@pytest.mark.parametrize(
    ("speed_weight", "totals", "winner"),
    [(0.0, (3.0164, 2.05, 4.2164), 1), (0.5, (5.4164, 12.05, 30.6164), 0)],
)
def test_weight_changes_cheapest_prediction(speed_weight, totals, winner):
    scores = [
        sum(trajectory_cost(predict(acceleration), TARGET, speed_weight))
        for acceleration in (-2.0, 0.0, 2.0)
    ]
    assert scores == pytest.approx(totals)
    assert scores.index(min(scores)) == winner
