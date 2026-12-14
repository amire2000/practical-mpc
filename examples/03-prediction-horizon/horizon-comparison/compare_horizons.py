"""Compare one coasting prediction across three horizons."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "01-predict-movement" / "ball-on-a-line"))
from predict_movement import DT, predict


SAMPLE_TIME = DT
MARKER = 6.0


def main():
    """Print the endpoint of each prediction and plot it on shared axes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(1, 3, sharex=True, sharey=True, figsize=(10, 3.5), layout="constrained")
    print(f"Sample time: {SAMPLE_TIME:g} s   Marker: {MARKER:g} m")
    # --8<-- [start:horizons]
    for axis, steps in zip(axes, (5, 10, 20)):
        # Change only how many times we advance the same coasting model.
        samples = predict(0.0, steps=steps, dt=SAMPLE_TIME)
        times, positions, _ = zip(*samples)
        duration = steps * SAMPLE_TIME
        print(f"{steps:2} samples | horizon {duration:g} s | final position {positions[-1]:g} m")
        axis.plot(times, positions, "o-", markersize=3, color="#2459a6")
        axis.axhline(MARKER, color="#b32645", linestyle=":", label=f"Marker ({MARKER:g} m)")
        axis.set(title=f"{steps} samples · {duration:g} s", xlabel="Time (s)")
        axis.grid(alpha=0.25)
    # --8<-- [end:horizons]
    axes[0].set_ylabel("Position (m)")
    axes[0].legend(loc="upper left")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
