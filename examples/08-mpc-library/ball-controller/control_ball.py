"""Compare a do-mpc ball controller with the Module 05 sequence search."""

import argparse
import math
from pathlib import Path
import sys

import do_mpc
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "05-receding-horizon" / "push-recovery"))
from replan_after_push import DECISIONS, DT, TARGET, run as run_search, simulate
from search_commands import ACTIONS, SPEED_WEIGHT, STEPS

ACCELERATION_LIMIT = max(map(abs, ACTIONS))
TOLERANCE = 1e-6


# --8<-- [start:model]
def build_model():
    """Describe one constant-acceleration sample using symbolic variables."""
    model = do_mpc.model.Model("discrete")
    position = model.set_variable("_x", "position")
    velocity = model.set_variable("_x", "velocity")
    acceleration = model.set_variable("_u", "acceleration")
    next_position, next_velocity = simulate(position, velocity, acceleration, DT)
    model.set_rhs("position", next_position)
    model.set_rhs("velocity", next_velocity)
    model.setup()
    return model
# --8<-- [end:model]


# --8<-- [start:controller]
def build_controller(speed_limit, *, store_full_solution=False):
    """Configure the tracking cost and hard bounds, including terminal speed."""
    model = build_model()
    mpc = do_mpc.controller.MPC(model)
    mpc.settings.t_step = DT
    mpc.settings.n_horizon = STEPS
    mpc.settings.use_terminal_bounds = True
    mpc.settings.store_full_solution = store_full_solution
    mpc.settings.supress_ipopt_output()

    tracking_cost = (model.x["position"] - TARGET)**2 + SPEED_WEIGHT * model.x["velocity"]**2
    mpc.set_objective(lterm=tracking_cost, mterm=tracking_cost)
    mpc.set_rterm(acceleration=0.0)

    mpc.bounds["lower", "_u", "acceleration"] = -ACCELERATION_LIMIT
    mpc.bounds["upper", "_u", "acceleration"] = ACCELERATION_LIMIT
    mpc.bounds["lower", "_x", "velocity"] = -speed_limit
    mpc.bounds["upper", "_x", "velocity"] = speed_limit
    mpc.setup()
    return mpc
# --8<-- [end:controller]


# --8<-- [start:feedback]
def run_controller(mpc, speed_limit):
    """Record the state and command at each sample of a closed-loop run."""
    states = [(0.0, 0.0)]
    commands = []
    mpc.x0 = np.array([[0.0], [0.0]])
    mpc.set_initial_guess()

    for step in range(DECISIONS):
        position, velocity = states[-1]
        try:
            command = mpc.make_step(np.array([[position], [velocity]])).item()
        except RuntimeError as error:
            raise RuntimeError(f"do-mpc solve failed at sample {step}: {error}") from error
        if not mpc.solver_stats["success"]:
            status = mpc.solver_stats["return_status"]
            raise RuntimeError(f"do-mpc solve failed at sample {step}: {status}")
        if not math.isfinite(command) or abs(command) > ACCELERATION_LIMIT + TOLERANCE:
            raise RuntimeError(f"Invalid acceleration at sample {step}: {command}")

        next_state = simulate(position, velocity, command, DT)
        if abs(next_state[1]) > speed_limit + TOLERANCE:
            raise RuntimeError(f"Speed limit exceeded after sample {step}: {next_state[1]}")
        states.append(next_state)
        commands.append(command)
    return states, commands
# --8<-- [end:feedback]


def plot_runs(runs, speed_limit, save):
    """Overlay measured positions, signed velocities and held accelerations."""
    import matplotlib

    if save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    times = [step * DT for step in range(DECISIONS + 1)]
    figure, (position, velocity, acceleration) = plt.subplots(
        3, 1, sharex=True, figsize=(8, 8), layout="constrained"
    )
    position.axhline(TARGET, color="#9c4221", linestyle=":", label="Target")
    velocity.axhline(speed_limit, color="#9c4221", linestyle=":", label="do-mpc speed bounds")
    velocity.axhline(-speed_limit, color="#9c4221", linestyle=":")
    for label, states, commands, style, color in runs:
        positions, velocities = zip(*states)
        position.plot(times, positions, style, color=color, label=label)
        velocity.plot(times, velocities, style, color=color)
        acceleration.stairs(commands, times, baseline=None, linestyle=style, color=color)

    position.set_ylabel("Position (m)")
    velocity.set_ylabel("Velocity (m/s)")
    acceleration.set(ylabel="Acceleration (m/s²)", xlabel="Time (s)")
    position.legend()
    velocity.legend()
    for axis in (position, velocity, acceleration):
        axis.grid(alpha=0.25)
    if save:
        save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(save, format="png", dpi=150)
        print(f"Saved {save}")
    else:
        plt.show()


def main():
    """Run both controllers, report measured results and show or save the plot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speed-limit", type=float, default=2.0, help="do-mpc speed limit in m/s")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()
    if not math.isfinite(args.speed_limit) or args.speed_limit <= 0:
        parser.error("--speed-limit must be finite and positive")
    try:
        states, commands = run_controller(build_controller(args.speed_limit), args.speed_limit)
    except RuntimeError as error:
        parser.exit(1, f"{error}\n")

    decisions, final_state = run_search(push=0.0)
    search_states = [samples[0][1:] for _, samples, _ in decisions] + [final_state]
    search_commands = [plan[0][0] for plan in decisions]
    runs = (
        ("Module 05 search", search_states, search_commands, "--", "#2459a6"),
        ("do-mpc", states, commands, "-", "#16716b"),
    )
    for label, trajectory, _, _, _ in runs:
        position, velocity = trajectory[-1]
        peak_speed = max(abs(speed) for _, speed in trajectory)
        print(f"{label}: final error {abs(TARGET - position):.3f} m, "
              f"final speed {abs(velocity):.3f} m/s, peak speed {peak_speed:.3f} m/s")

    plot_runs(runs, args.speed_limit, args.save)


if __name__ == "__main__":
    main()
