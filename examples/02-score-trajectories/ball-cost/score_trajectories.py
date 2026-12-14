"""Score the three ball predictions using position error and speed."""

import argparse
import math
from pathlib import Path
import sys

# Both lessons use the same predictor from the first lab.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "01-predict-movement" / "ball-on-a-line"))
from predict_movement import TRIALS, predict


TARGET = 1.5


# --8<-- [start:cost]
def trajectory_cost(samples, target, speed_weight):
    """Return the position and weighted speed contributions across future samples."""
    position_cost = 0.0
    speed_cost = 0.0
    # The initial state is shared, so score only what the commands can change.
    for _, position, velocity in samples[1:]:
        position_cost += (target - position) ** 2
        speed_cost += speed_weight * velocity**2
    return position_cost, speed_cost
# --8<-- [end:cost]


def main():
    """Rank the predictions and show or export their score breakdown."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speed-weight", type=float, default=0.5, help="Weight on squared speed")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()
    if not math.isfinite(args.speed_weight) or args.speed_weight < 0:
        parser.error("--speed-weight must be finite and non-negative")

    rows = []
    for action, acceleration, color, style in TRIALS:
        samples = predict(acceleration)
        costs = trajectory_cost(samples, TARGET, args.speed_weight)
        rows.append((action, samples, costs, color, style))
    totals = [sum(costs) for _, _, costs, _, _ in rows]
    if not all(math.isfinite(total) for total in totals):
        parser.error("--speed-weight is too large for this experiment")

    winner = min(range(len(totals)), key=totals.__getitem__)
    print(f"Marker: {TARGET:g} m   Speed weight: {args.speed_weight:g}")
    print(f"{'Command':<12}{'Position cost':>14}{'Speed cost':>13}{'Total':>10}")
    for (action, _, (position_cost, speed_cost), _, _), total in zip(rows, totals):
        print(f"{action:<12}{position_cost:>14.4f}{speed_cost:>13.4f}{total:>10.4f}")
    print(f"Lowest cost: {rows[winner][0]}")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    figure, (path_plot, cost_plot) = plt.subplots(2, 1, figsize=(8, 7), layout="constrained")
    path_plot.set(title="Predicted movement", xlabel="Time (s)", ylabel="Position (m)")
    path_plot.axhline(TARGET, color="#b32645", linestyle=":", label=f"Marker ({TARGET:g} m)")
    for action, samples, _, color, style in rows:
        times, positions, _ = zip(*samples)
        path_plot.plot(times, positions, style, color=color, marker="o", label=action)
    path_plot.legend(loc="upper left")
    path_plot.grid(alpha=0.25)

    labels = [action for action, *_ in rows]
    position_costs = [costs[0] for _, _, costs, _, _ in rows]
    speed_costs = [costs[1] for _, _, costs, _, _ in rows]
    cost_plot.bar(labels, position_costs, color="#2459a6", label="Squared position error")
    speed_bars = cost_plot.bar(
        labels, speed_costs, bottom=position_costs, color="#d99b29", label="Weighted squared speed"
    )
    cost_plot.bar_label(speed_bars, labels=[f"{total:.2f}" for total in totals], padding=4)
    cost_plot.margins(y=0.15)
    cost_plot.set(
        title=f"Trajectory scores · speed weight {args.speed_weight:g} · lowest: {labels[winner]}",
        ylabel="Cost",
    )
    cost_plot.legend(loc="upper left")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
