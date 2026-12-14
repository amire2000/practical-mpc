"""Compare PID and brute-force MPC on the same acceleration-limited ball."""

import argparse
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "05-receding-horizon" / "push-recovery"))
from replan_after_push import DECISIONS, PUSH_STEP
from search_commands import ACTIONS, DT, TARGET, candidates, cheapest
from predict_movement import simulate


POSITION_TOLERANCE = 0.10
VELOCITY_TOLERANCE = 0.10
LOWER_ACCELERATION = min(ACTIONS)
UPPER_ACCELERATION = max(ACTIONS)


# --8<-- [start:controllers]
class PositionPID:
    """Use position error, its integral, and velocity to command acceleration."""

    def __init__(self, kp=1.5, ki=0.01, kd=2.4):
        """Store the gains and start with an empty integral."""
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0.0

    def __call__(self, position, velocity):
        """Compute the bounded acceleration for one sample."""
        error = TARGET - position
        integral = self.integral + error * DT
        # For a fixed marker, error changes at the negative of the ball's velocity.
        proportional_and_derivative = self.kp * error - self.kd * velocity
        requested = proportional_and_derivative + self.ki * integral
        if (requested > UPPER_ACCELERATION and error > 0) or (
            requested < LOWER_ACCELERATION and error < 0
        ):
            # Freeze the integral when adding error would deepen saturation.
            requested = proportional_and_derivative + self.ki * self.integral
        else:
            self.integral = integral
        return min(UPPER_ACCELERATION, max(LOWER_ACCELERATION, requested))


def mpc_command(position, velocity):
    """Search the Module 04 candidates and apply the first planned action."""
    commands, _, _ = cheapest(candidates(position, velocity, TARGET))
    return commands[0]
# --8<-- [end:controllers]


# --8<-- [start:benchmark]
def run(controller, push=0.0):
    """Return measured states, applied commands, and individual decision times."""
    states = [(0.0, 0.0)]
    commands = []
    decision_times = []
    for step in range(DECISIONS):
        position, velocity = states[-1]
        if step == PUSH_STEP:
            velocity += push
            states[-1] = (position, velocity)

        # Measure the controller call alone, then advance the common plant.
        start = perf_counter_ns()
        acceleration = controller(position, velocity)
        decision_times.append(perf_counter_ns() - start)
        commands.append(acceleration)
        states.append(simulate(position, velocity, acceleration, DT))
    return states, commands, decision_times


def settling_time(states):
    """Find the first sampled time that remains in both bands through the run."""
    last_outside = -1
    for step, (position, velocity) in enumerate(states):
        if abs(TARGET - position) > POSITION_TOLERANCE or abs(velocity) > VELOCITY_TOLERANCE:
            last_outside = step
    if last_outside == len(states) - 1:
        return None
    return (last_outside + 1) * DT
# --8<-- [end:benchmark]


def main():
    """Print and plot the outcome of both controllers on one scenario."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--push", default=0.0, type=float, help="Shared velocity jump at 1.6 s, in m/s")
    parser.add_argument("--save", type=Path, help="Save a PNG instead of opening a window")
    args = parser.parse_args()
    if not math.isfinite(args.push) or abs(args.push) > 10:
        parser.error("--push must be between -10 and 10 m/s")

    pid = PositionPID()
    trials = [
        ("PID", "#2459a6", "-", run(pid, args.push)),
        ("MPC", "#9c4221", "--", run(mpc_command, args.push)),
    ]
    print(f"Target {TARGET:g} m | step {DT:g} s | {DECISIONS} decisions | push {args.push:+g} m/s")
    print(f"PID gains: kp={pid.kp:g}, ki={pid.ki:g}, kd={pid.kd:g} | MPC actions: {ACTIONS}")
    print(f"Settling bands: ±{POSITION_TOLERANCE:.2f} m and ±{VELOCITY_TOLERANCE:.2f} m/s")
    print(f"{'Controller':<12}{'Overshoot (m)':>15}{'Final error (m)':>17}{'Settle (s)':>15}{'Median (µs)':>14}")
    for label, _, _, (states, _, decision_times) in trials:
        overshoot = max(0, max(position for position, _ in states) - TARGET)
        error = abs(TARGET - states[-1][0])
        settled = settling_time(states)
        settling = "Outside bands" if settled is None else f"{settled:.2f}"
        print(f"{label:<12}{overshoot:>15.3f}{error:>17.3f}{settling:>15}{median(decision_times) / 1000:>14.1f}")

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, (position_plot, velocity_plot, acceleration_plot) = plt.subplots(
        3, 1, sharex=True, figsize=(8, 8), layout="constrained"
    )
    times = [step * DT for step in range(DECISIONS + 1)]
    for label, color, style, (states, commands, _) in trials:
        positions, velocities = zip(*states)
        position_plot.plot(times, positions, style, color=color, label=label)
        velocity_times = times
        if args.push:
            # Show the pre-push and post-push speeds at the same timestamp.
            step = PUSH_STEP
            velocity_times = times[:step] + times[step:step + 1] + times[step:]
            velocities = (*velocities[:step], velocities[step] - args.push, *velocities[step:])
        velocity_plot.plot(velocity_times, velocities, style, color=color)
        acceleration_plot.stairs(commands, times, baseline=None, color=color, linestyle=style)

    position_plot.axhline(TARGET, color="#526177", linestyle=":", label=f"Target ({TARGET:g} m)")
    position_plot.legend(loc="lower right")
    position_plot.set(title="PID and MPC on the same ball", ylabel="Position (m)")
    velocity_plot.set(ylabel="Velocity (m/s)")
    acceleration_plot.set(xlabel="Time (s)", ylabel="Acceleration (m/s²)", ylim=(-2.35, 2.35))
    for axis in (position_plot, velocity_plot, acceleration_plot):
        if args.push:
            axis.axvline(PUSH_STEP * DT, color="#526177", alpha=0.65, linestyle=":")
        axis.grid(alpha=0.25)

    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save, format="png", dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
