"""Apply one MPC command at a time and replan after a brief push."""

import argparse
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "04-brute-force-mpc" / "sequence-search"))
from search_commands import DT, TARGET, candidates, cheapest
from predict_movement import simulate


DECISIONS = 50
PUSH_STEP = 8


# --8<-- [start:replan]
def run(push):
    """Return each chosen prediction and the final measured position and velocity."""
    position, velocity = 0.0, 0.0
    decisions = []
    for step in range(DECISIONS):
        if step == PUSH_STEP:
            # The push changes the measured velocity before we make a new plan.
            velocity += push
        plan = cheapest(candidates(position, velocity, TARGET))
        decisions.append(plan)
        commands, _, _ = plan
        position, velocity = simulate(position, velocity, commands[0], DT)
    return decisions, (position, velocity)
# --8<-- [end:replan]


def main():
    """Print the effect of the push and animate or export the run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--push", type=float, default=2.0, help="Velocity change in m/s")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening the animation")
    args = parser.parse_args()
    if not math.isfinite(args.push) or abs(args.push) > 10:
        parser.error("--push must be between -10 and 10 m/s")

    decisions, (position, velocity) = run(args.push)
    old_commands, old_samples, _ = decisions[PUSH_STEP - 1]
    new_commands, new_samples, _ = decisions[PUSH_STEP]
    push_time = PUSH_STEP * DT
    print(f"Push at {push_time:g} s: {args.push:+g} m/s")
    print(f"Expected velocity: {old_samples[1][2]:.2f} m/s   Measured velocity: {new_samples[0][2]:.2f} m/s")
    print(f"Next command before the push: {old_commands[1]:+g} m/s²")
    print(f"Revised command after the push: {new_commands[0]:+g} m/s²")
    print(f"Final state at {DECISIONS * DT:g} s: p={position:.2f} m   v={velocity:z.2f} m/s")
    print(f"Distance from marker: {abs(TARGET - position):.2f} m")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    figure, (history, comparison) = plt.subplots(2, 1, figsize=(8, 7), layout="constrained")
    times = [step * DT for step in range(len(decisions) + 1)]
    positions = [samples[0][1] for _, samples, _ in decisions] + [position]
    history.set(title="Closed-loop motion", xlabel="Time (s)", ylabel="Position (m)")
    history.axhline(TARGET, color="#b32645", linestyle=":", label=f"Marker ({TARGET:g} m)")
    history.axvline(push_time, color="#9ca3af", linestyle=":", label="Push time")
    history.plot(times, positions, color="#2459a6", label="Executed path")

    comparison.set(title="Forecasts around the push", xlabel="Time (s)", ylabel="Velocity (m/s)")
    for samples, start, label, color, style in (
        (old_samples, times[PUSH_STEP - 1], "Previous plan", "#9c4221", "--"),
        (new_samples, push_time, "Revised plan", "#16716b", "-"),
    ):
        comparison.plot(
            [start + time for time, _, _ in samples],
            [speed for _, _, speed in samples],
            style, color=color, marker="o", label=label,
        )
    comparison.axvline(push_time, color="#9ca3af", linestyle=":", label="Push time")
    comparison.legend(loc="upper right")
    for axis in (history, comparison):
        axis.grid(alpha=0.25)

    if args.save:
        history.legend(loc="lower right")
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
        return

    executed = history.lines[-1]
    forecast, = history.plot([], [], "--", color="#16716b", label="Current forecast")
    state, = history.plot([], [], "o", color="#2459a6")
    history.set_xlim(0, times[-1] + decisions[-1][1][-1][0] - DT)
    predicted_positions = [p for _, samples, _ in decisions for _, p, _ in samples]
    history.set_ylim(min(predicted_positions + positions) - 0.5, max(predicted_positions + positions + [TARGET]) + 0.5)
    history.legend(loc="lower right")

    def draw(frame):
        """Reveal executed motion up to the frame and draw its current forecast."""
        executed.set_data(times[:frame + 1], positions[:frame + 1])
        state.set_data([times[frame]], [positions[frame]])
        if frame == len(decisions):
            forecast.set_data([], [])
        else:
            samples = decisions[frame][1]
            forecast.set_data(
                [times[frame] + time for time, _, _ in samples],
                [predicted_position for _, predicted_position, _ in samples],
            )

    animation = FuncAnimation(figure, draw, frames=len(times), interval=120, repeat=False)
    plt.show()


if __name__ == "__main__":
    main()
