"""Compare three one-second predictions for a ball moving along a line."""

import argparse
import math
from pathlib import Path


DT = 0.2
STEPS = 5
TRIALS = (
    ("Brake", -2.0, "#9c4221", "-"),
    ("Coast", 0.0, "#2459a6", "--"),
    ("Accelerate", 2.0, "#16716b", "-."),
)


# --8<-- [start:prediction]
def simulate(position, velocity, acceleration, dt):
    """Advance position and velocity through one constant-acceleration sample."""
    # Use the velocity at the start of the sample for the displacement.
    position += velocity * dt + 0.5 * acceleration * dt**2
    velocity += acceleration * dt
    return position, velocity


def rollout(commands, position, velocity, dt):
    """Predict future samples for a sequence of accelerations."""
    samples = [(0.0, position, velocity)]
    for step, acceleration in enumerate(commands, start=1):
        position, velocity = simulate(position, velocity, acceleration, dt)
        samples.append((step * dt, position, velocity))
    return samples


def predict(acceleration, steps=STEPS, dt=DT):
    """Predict a trial that holds one acceleration from the original state."""
    # Restart each trial from the same state so only the command differs.
    return rollout([acceleration] * steps, 0.0, 2.0, dt)
# --8<-- [end:prediction]


def main():
    """Print endpoints and display the plot or export it without a window."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=float, default=10.0, help="Marker position in metres")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()
    if not math.isfinite(args.target):
        parser.error("--target must be finite")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")

    import matplotlib.pyplot as plt
    from matplotlib.widgets import Slider

    figure, (position_plot, velocity_plot) = plt.subplots(
        2, 1, sharex=True, figsize=(8, 6), layout="constrained"
    )
    position_plot.set(title="Three futures from the same state", ylabel="Position (m)")
    velocity_plot.set(xlabel="Time (s)", ylabel="Velocity (m/s)")
    print("Initial state   p=0.00 m   v=2.00 m/s")
    print(f"Marker at {args.target:g} m   |   Five samples of {DT:g} s")
    for action, acceleration, color, style in TRIALS:
        times, positions, velocities = zip(*predict(acceleration))
        label = f"{action} ({acceleration:+g} m/s²)"
        position_plot.plot(times, positions, style, color=color, marker="o", label=label)
        velocity_plot.plot(times, velocities, style, color=color, marker="o")
        print(f"{action:<10} a={acceleration:+.1f} m/s²   p={positions[-1]:.2f} m   v={velocities[-1]:z.2f} m/s")

    marker = position_plot.axhline(args.target, color="#b32645", linestyle=":", label="Marker")
    position_plot.legend(loc="upper left")
    for axis in (position_plot, velocity_plot):
        axis.grid(alpha=0.25)
    velocity_plot.set_xticks([sample * DT for sample in range(STEPS + 1)])

    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
        return

    # Give the slider its own space below the plots.
    figure.get_layout_engine().set(rect=(0, 0.10, 1, 0.90))
    marker_slider = Slider(
        figure.add_axes((0.20, 0.04, 0.66, 0.035)),
        "Marker (m)",
        min(0.0, args.target),
        max(10.0, args.target),
        valinit=args.target,
    )
    position_plot.set_ylim(min(-0.5, args.target - 0.5), max(10.5, args.target + 0.5))

    def move_marker(target):
        """Move only the target line so the simulated trajectories stay comparable."""
        marker.set_ydata([target, target])
        figure.canvas.draw_idle()

    marker_slider.on_changed(move_marker)
    plt.show()


if __name__ == "__main__":
    main()
