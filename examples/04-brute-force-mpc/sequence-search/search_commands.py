"""Find the cheapest of 243 five-command predictions for the ball."""

import argparse
from itertools import product
from operator import itemgetter
from pathlib import Path
import sys

EXAMPLES = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(EXAMPLES / "01-predict-movement" / "ball-on-a-line"),
    str(EXAMPLES / "02-score-trajectories" / "ball-cost"),
]
from predict_movement import DT, STEPS, TRIALS, rollout
from score_trajectories import trajectory_cost


ACTIONS = tuple(acceleration for _, acceleration, _, _ in TRIALS)
TARGET = 10.0
SPEED_WEIGHT = 0.5


# --8<-- [start:search]
def candidates(position, velocity, target):
    """Yield each command sequence, its predicted samples and its total cost."""
    for commands in product(ACTIONS, repeat=STEPS):
        # Every candidate starts from the same state and gets five future samples.
        samples = rollout(commands, position, velocity, DT)
        score = sum(trajectory_cost(samples, target, SPEED_WEIGHT))
        yield commands, samples, score


def cheapest(predictions):
    """Return the first candidate with the lowest total cost."""
    return min(predictions, key=itemgetter(2))
# --8<-- [end:search]


def main():
    """Display the winning sequence and plot every candidate prediction."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()

    predictions = list(candidates(0.0, 0.0, TARGET))
    commands, samples, score = cheapest(predictions)
    print(f"Candidates: {len(predictions)}")
    print(f"Lowest-cost plan (m/s²): {commands}")
    print(f"Total cost: {score:.4f}")
    print(f"First command: {commands[0]:+g} m/s²")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    figure, (path, action) = plt.subplots(2, 1, sharex=True, figsize=(8, 6), layout="constrained")
    path.add_collection(LineCollection(
        [[(time, position) for time, position, _ in trial] for _, trial, _ in predictions],
        colors="#9ca3af", alpha=0.25, label="Candidate paths",
    ))
    times, positions, _ = zip(*samples)
    path.plot(times, positions, "o--", color="#16716b", label="Lowest-cost path")
    path.set(ylabel="Position (m)", title=f"{len(predictions)} predictions toward a marker at {TARGET:g} m")
    path.legend(loc="upper left")
    action.stairs(commands, times, color="#2459a6", baseline=None)
    action.set(xlabel="Time (s)", ylabel="Acceleration (m/s²)", ylim=(-2.5, 2.5), yticks=ACTIONS)
    for axis in (path, action):
        axis.grid(alpha=0.25)
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
