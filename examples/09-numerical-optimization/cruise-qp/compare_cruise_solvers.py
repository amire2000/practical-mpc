"""Compare OSQP and IPOPT on the same linear cruise-control decision."""

from pathlib import Path
import sys
from statistics import median
from time import perf_counter

import cvxpy as cp
import numpy as np

LAB = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(LAB), str(LAB / "adaptive-cruise")]
from follow_car import build_solver
from lab_tools import lab_args, plot_series
from models import BRAKE, CAR_DT, CAR_STEPS, THROTTLE, cruise_cost, cruise_prediction


# --8<-- [start:solve]
def build_qp(measurements, weight):
    """Build a QP with affine predictions and convex squared penalties."""
    acceleration = cp.Variable(CAR_STEPS)
    commands = [acceleration[k] for k in range(CAR_STEPS)]
    gaps, speeds = cruise_prediction(commands, *measurements[:3])
    cost = cruise_cost(commands, gaps, speeds, measurements[3], weight, cp.square)
    problem = cp.Problem(cp.Minimize(cost),
                         [acceleration >= BRAKE, acceleration <= THROTTLE,
                          cp.hstack(speeds) >= 0])

    def solve():
        """Run OSQP and return its command vector after checking status."""
        problem.solve(solver=cp.OSQP, warm_start=False, eps_abs=1e-7, eps_rel=1e-7)
        if problem.status != cp.OPTIMAL:
            raise RuntimeError(problem.status)
        return acceleration.value.copy()

    return solve
# --8<-- [end:solve]


def main():
    """Time warmed-up solver calls and compare their feasibility and commands."""
    args = lab_args(__doc__)
    measurements = [20.0, 15.0, 12.0, -0.4]
    weight = 12.0
    ipopt = build_solver(weight)
    solvers = [("CVXPY / OSQP", build_qp(measurements, weight)),
               ("Opti / IPOPT", lambda: ipopt(measurements))]
    time = CAR_DT * np.arange(CAR_STEPS)
    commands, gaps = [], []
    for label, solve in solvers:
        solve()
        elapsed = []
        for _ in range(10):
            start = perf_counter()
            plan = solve()
            elapsed.append(1000 * (perf_counter() - start))
        predicted_gaps, speeds = cruise_prediction(plan, *measurements[:3])
        violation = max(0.0, BRAKE - min(plan), max(plan) - THROTTLE, -min(speeds))
        if violation > 1e-5:
            raise RuntimeError(f"{label} violated a bound by {violation}")
        print(f"{label}: first {plan[0]:.4f} m/s², violation {violation:.2e}, "
              f"median decision {median(elapsed):.3f} ms")
        commands.append((label, time, plan))
        gaps.append((label, time + CAR_DT, predicted_gaps))
    np.testing.assert_allclose(commands[0][2], commands[1][2], atol=1e-5)
    plot_series(args.save, [("Acceleration (m/s²)", commands), ("Gap (m)", gaps)])


if __name__ == "__main__":
    main()
