import pytest

from compare_horizons import SAMPLE_TIME, predict


@pytest.mark.parametrize(("steps", "duration"), [(5, 1.0), (10, 2.0), (20, 4.0)])
def test_coasting_endpoints(steps, duration):
    samples = predict(0.0, steps=steps, dt=SAMPLE_TIME)
    assert len(samples) == steps + 1
    assert samples[-1] == pytest.approx((duration, 2 * duration, 2.0))
