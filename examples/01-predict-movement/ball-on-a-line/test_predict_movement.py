import pytest

from predict_movement import predict, simulate


def test_first_braking_sample():
    assert simulate(0.0, 2.0, -2.0, 0.2) == pytest.approx((0.36, 1.6))


@pytest.mark.parametrize(
    ("acceleration", "position", "velocity"),
    [(-2.0, 1.0, 0.0), (0.0, 2.0, 2.0), (2.0, 3.0, 4.0)],
)
def test_one_second_prediction(acceleration, position, velocity):
    samples = predict(acceleration)

    assert len(samples) == 6
    assert samples[0] == (0.0, 0.0, 2.0)
    assert [time for time, _, _ in samples] == pytest.approx([0, 0.2, 0.4, 0.6, 0.8, 1])
    assert samples[-1] == pytest.approx((1.0, position, velocity))
