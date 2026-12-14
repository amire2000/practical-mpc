"""Compare one Opti decision with the Module 08 do-mpc controller."""

from pathlib import Path
import sys

import casadi as ca
import numpy as np

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from lab_tools import bound, configure_ipopt, lab_args, plot_series
from models import BALL_ACCEL, BALL_DT, BALL_SPEED, BALL_STEPS, ball_cost, ball_prediction


# --8<-- [start:solve]
def solve_ball():
    """Minimize the cost of the five future ball states."""
    problem = ca.Opti()
    acceleration = problem.variable(BALL_STEPS)
    commands = [acceleration[k] for k in range(BALL_STEPS)]
    positions, speeds = ball_prediction(commands)
    bound(problem, commands, -BALL_ACCEL, BALL_ACCEL)
    bound(problem, speeds, -BALL_SPEED, BALL_SPEED)
    problem.minimize(ball_cost(positions, speeds))
    configure_ipopt(problem)
    solution = problem.solve()
    return solution.value(acceleration)
# --8<-- [end:solve]


# --8<-- [start:reference]
def do_mpc_plan():
    """Read the full first-input prediction from the Module 08 controller."""
    sys.path.insert(0, str(LAB.parent / "08-mpc-library/ball-controller"))
    from control_ball import build_controller

    controller = build_controller(BALL_SPEED, store_full_solution=True)
    initial = np.zeros((2, 1))
    controller.x0 = initial
    controller.set_initial_guess()
    first = controller.make_step(initial).item()
    if not controller.solver_stats["success"]:
        raise RuntimeError(controller.solver_stats["return_status"])
    commands = controller.data.prediction(("_u", "acceleration")).reshape(-1)
    np.testing.assert_allclose(commands[0], first)
    return commands
# --8<-- [end:reference]


def compare(path, plans):
    """Check feasibility and report and plot each plan on a common basis."""
    time = BALL_DT * np.arange(1, BALL_STEPS + 1)
    positions, speeds, inputs = [], [], []
    for label, plan in plans:
        p, v = ball_prediction(plan)
        if max(abs(plan)) > BALL_ACCEL + 1e-5 or max(map(abs, v)) > BALL_SPEED + 1e-5:
            raise RuntimeError(f"{label} returned an infeasible plan")
        print(f"{label}: first command {plan[0]:.4f} m/s², future cost {ball_cost(p, v):.4f}")
        positions.append((label, time, p))
        speeds.append((label, time, v))
        inputs.append((label, time - BALL_DT, plan))
    plot_series(path, [("Position (m)", positions), ("Speed (m/s)", speeds),
                       ("Acceleration (m/s²)", inputs)])


def main():
    """Run the matched comparison and verify agreement."""
    args = lab_args(__doc__)
    opti, library = solve_ball(), do_mpc_plan()
    np.testing.assert_allclose(opti, library, atol=1e-5)
    compare(args.save, [("Opti / IPOPT", opti), ("do-mpc", library)])


if __name__ == "__main__":
    main()
