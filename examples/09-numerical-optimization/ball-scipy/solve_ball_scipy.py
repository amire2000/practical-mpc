"""Solve the same ball problem with SciPy's SLSQP optimizer."""

from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from scipy.optimize import minimize

LAB = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(LAB), str(LAB / "ball-opti")]
from lab_tools import lab_args
from models import BALL_ACCEL, BALL_SPEED, BALL_STEPS, ball_cost, ball_prediction
from solve_ball import compare, solve_ball


# --8<-- [start:solve]
def solve_scipy():
    """Optimize the ball commands using numerical cost and margin functions."""
    def objective(commands):
        """Return the future-state cost of a candidate."""
        return ball_cost(*ball_prediction(commands))

    def speed_margins(commands):
        """Return nonnegative margins for speeds within both limits."""
        speeds = np.array(ball_prediction(commands)[1])
        return np.r_[BALL_SPEED - speeds, BALL_SPEED + speeds]

    result = minimize(objective, np.zeros(BALL_STEPS), method="SLSQP",
                      bounds=[(-BALL_ACCEL, BALL_ACCEL)] * BALL_STEPS,
                      constraints={"type": "ineq", "fun": speed_margins},
                      options={"ftol": 1e-10})
    if not result.success:
        raise RuntimeError(result.message)
    return result.x
# --8<-- [end:solve]


def main():
    """Check SciPy against the Opti plan and graph the comparison."""
    args = lab_args(__doc__)
    plans = []
    for label, solve in (("SciPy / SLSQP", solve_scipy), ("Opti / IPOPT", solve_ball)):
        start = perf_counter()
        plan = solve()
        print(f"{label}: setup and solve {1000 * (perf_counter() - start):.3f} ms")
        plans.append((label, plan))
    scipy, opti = (plan for _, plan in plans)
    np.testing.assert_allclose(scipy, opti, atol=1e-4)
    compare(args.save, plans)


if __name__ == "__main__":
    main()
