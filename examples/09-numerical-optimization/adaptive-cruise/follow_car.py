"""Replan the following gap as a simulated lead car slows down."""

from pathlib import Path
import sys

import casadi as ca
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab_tools import bound, configure_ipopt, lab_args, plot_series
from models import BRAKE, CAR_DT, CAR_STEPS, HEADWAY, STANDSTILL, THROTTLE
from models import cruise_cost, cruise_prediction


# --8<-- [start:solve]
def build_solver(weight):
    """Build a reusable Opti problem whose inputs are the latest measurements."""
    problem = ca.Opti()
    inputs = problem.parameter(4)
    acceleration = problem.variable(CAR_STEPS)
    commands = [acceleration[k] for k in range(CAR_STEPS)]
    gaps, speeds = cruise_prediction(commands, inputs[0], inputs[1], inputs[2])
    bound(problem, commands, BRAKE, THROTTLE)
    problem.subject_to(ca.vertcat(*speeds) >= 0)
    problem.minimize(cruise_cost(commands, gaps, speeds, inputs[3], weight, ca.sumsqr))
    configure_ipopt(problem)

    def solve(measurements):
        """Set gap, ego speed, lead speed and previous command, then solve."""
        problem.set_value(inputs, measurements)
        return problem.solve().value(acceleration)

    return solve
# --8<-- [end:solve]


# --8<-- [start:simulate]
def simulate(weight):
    """Apply one command per sample while the lead car brakes independently."""
    solve = build_solver(weight)
    gap, speed, lead, previous = 23.0, 15.0, 15.0, 0.0
    history = [(gap, speed, lead)]
    commands = []
    for step in range(64):
        command = float(solve([gap, speed, lead, previous])[0])
        lead_acceleration = -2.0 if 12 <= step < 24 else 0.0
        predicted_gap, predicted_speed = cruise_prediction([command], gap, speed, lead)
        gap = predicted_gap[0] + 0.5 * CAR_DT**2 * lead_acceleration
        speed = predicted_speed[0]
        lead += CAR_DT * lead_acceleration
        history.append((gap, speed, lead))
        commands.append(command)
        previous = command
    return np.array(history), np.array(commands)
# --8<-- [end:simulate]


def main():
    """Compare minimum gap and largest command change at two weights."""
    args = lab_args(__doc__)
    time = CAR_DT * np.arange(65)
    gap_panels, command_series = [], []
    for weight in (0.2, 12.0):
        history, commands = simulate(weight)
        gap, speed, _ = history.T
        desired = STANDSTILL + HEADWAY * speed
        label = f"Change weight {weight:g}"
        change = np.max(np.abs(np.diff(commands, prepend=0)))
        print(f"{label}: minimum gap {gap.min():.2f} m, largest change {change:.2f} m/s²")
        gap_panels.append(("Gap (m)", [(label, time, gap), ("Desired gap", time, desired)]))
        command_series.append((label, time[:-1], commands))
    plot_series(args.save, [*gap_panels, ("Acceleration (m/s²)", command_series)])


if __name__ == "__main__":
    main()
