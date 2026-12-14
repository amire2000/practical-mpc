"""Reject MPC predictions that exceed a speed limit."""

import argparse
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "04-brute-force-mpc" / "sequence-search"))
from search_commands import ACTIONS, DT, TARGET, candidates, cheapest
from predict_movement import simulate


START_VELOCITY = 1.6
DEFAULT_SPEED_LIMIT = 2.0
SPEED_TOLERANCE = 1e-9


# --8<-- [start:constraint]
def within_speed_limit(velocity, speed_limit):
    """Check speed in either direction, with room for roundoff at the boundary."""
    return abs(velocity) <= speed_limit + SPEED_TOLERANCE


def classify_candidates(position, velocity, speed_limit):
    """Split the existing candidate predictions by their speed feasibility."""
    feasible, rejected = [], []
    for candidate in candidates(position, velocity, TARGET):
        _, samples, _ = candidate
        # Velocity changes linearly within a sample, so its endpoints bound the speed.
        if all(within_speed_limit(v, speed_limit) for _, _, v in samples):
            feasible.append(candidate)
        else:
            rejected.append(candidate)
    return feasible, rejected
# --8<-- [end:constraint]


# --8<-- [start:choice]
def choose_action(feasible, velocity):
    """Return the first command and its plan, or a one-step recovery command."""
    if feasible:
        plan = cheapest(feasible)
        return plan[0][0], plan

    # With no feasible plan, reduce the next sample's speed within the action bounds.
    recovery = min(ACTIONS, key=lambda a: (abs(velocity + a * DT), abs(a)))
    return recovery, None
# --8<-- [end:choice]


def main():
    """Print the decision and display feasible and rejected paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speed-limit", default=DEFAULT_SPEED_LIMIT, type=float, help="Maximum speed in m/s")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()
    if not math.isfinite(args.speed_limit) or args.speed_limit <= 0:
        parser.error("--speed-limit must be finite and positive")

    feasible, rejected = classify_candidates(0.0, START_VELOCITY, args.speed_limit)
    command, plan = choose_action(feasible, START_VELOCITY)
    next_position, next_velocity = simulate(0.0, START_VELOCITY, command, DT)
    unconstrained = cheapest(feasible + rejected)
    unconstrained_peak = max(abs(v) for _, _, v in unconstrained[1])

    print(f"Target: {TARGET:g} m | Initial velocity: {START_VELOCITY:g} m/s | Speed limit: {args.speed_limit:g} m/s")
    print(f"Allowed accelerations (m/s²): {ACTIONS}")
    print(f"Feasible: {len(feasible)} | Rejected: {len(rejected)}")
    print(f"Peak speed of cheapest plan before filtering: {unconstrained_peak:.2f} m/s")
    if plan is None:
        print("No feasible plan. Applying a one-step recovery command.")
    else:
        print(f"Lowest-cost feasible plan (m/s²): {plan[0]} | Cost: {plan[2]:.4f}")
    print(f"Applied: {command:+g} m/s² | Next position: {next_position:.2f} m | Next velocity: {next_velocity:.2f} m/s")
    if not within_speed_limit(next_velocity, args.speed_limit):
        print("Speed still exceeds the limit after this sample.")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    figure, (velocity_plot, position_plot) = plt.subplots(
        2, 1, sharex=True, figsize=(8, 7), layout="constrained"
    )
    for axis, sample_index in ((velocity_plot, 2), (position_plot, 1)):
        for group, color, style, label in (
            (rejected, "#a84d2e", "dashed", "Rejected predictions"),
            (feasible, "#557594", "solid", "Feasible predictions"),
        ):
            if group:
                paths = [[(row[0], row[sample_index]) for row in samples] for _, samples, _ in group]
                axis.add_collection(LineCollection(paths, colors=color, linestyles=style, alpha=0.18, label=label))
        axis.autoscale_view()
        axis.grid(alpha=0.25)
        if plan is None:
            recovery_samples = [(0.0, 0.0, START_VELOCITY), (DT, next_position, next_velocity)]
            axis.plot(
                [row[0] for row in recovery_samples], [row[sample_index] for row in recovery_samples],
                "o-", color="#2d3142", linewidth=2.5, label="Applied recovery step",
            )
        else:
            samples = plan[1]
            axis.plot(
                [row[0] for row in samples], [row[sample_index] for row in samples],
                "o-", color="#14695d", linewidth=2.5, label="Selected feasible plan",
            )

    velocity_plot.set_ylim(-2.4, 4.0)
    velocity_plot.axhline(args.speed_limit, color="#2d3142", linestyle=":", label="Speed limits")
    velocity_plot.axhline(-args.speed_limit, color="#2d3142", linestyle=":")
    velocity_plot.set(title=f"Speed limit: {args.speed_limit:g} m/s", ylabel="Velocity (m/s)")
    handles, labels = velocity_plot.get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncols=2)
    position_plot.set(xlabel="Prediction time (s)", ylabel="Position (m)")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
