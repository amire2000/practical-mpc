"""Test recovery after an unmodeled door opening."""

import argparse
from pathlib import Path

from schedule_room_heating import DT, LOW, run


def main():
    """Compare the disturbed and baseline trajectories and save or show the graph."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    parser.add_argument("--loss", type=float, default=2.0, help="Extra heat loss in kW")
    args = parser.parse_args()

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    baseline, baseline_power, _, _ = run(True)
    disturbed, power, _, outside = run(True, door_loss=args.loss)
    first_drop = 13
    recovery = next((i for i in range(first_drop, len(disturbed))
                     if disturbed[i] >= LOW - 1e-5), None)
    recovery_time = None if recovery is None else (recovery - first_drop) * DT * 60
    print(f"Minimum {min(disturbed):.2f} °C | outside {outside:.0f} min"
          f" | recovery {recovery_time} min | peak power {max(power):.2f} kW")
    if args.loss == 2.0:
        assert all(abs(a - b) < 1e-6 for a, b in zip(baseline[:13], disturbed[:13]))
        assert abs(disturbed[first_drop] - 18.1667) < 1e-3 and recovery_time == 15

    fig, (room, heat) = plt.subplots(2, 1, sharex=True, figsize=(8, 5), layout="constrained")
    times = [i * DT for i in range(len(baseline))]
    for temperatures, powers, label, color in [
        (baseline, baseline_power, "Door closed", "#215a81"),
        (disturbed, power, "Run with door event", "#bf4520"),
    ]:
        room.plot(times, temperatures, label=label, color=color)
        heat.stairs(powers, times, baseline=None, color=color)
    room.axhline(LOW, color="#2d3142", linestyle=":", label="Comfort minimum")
    for axis in (room, heat):
        axis.axvspan(3, 3.25, color="#2d3142", alpha=0.16, label="Door open: 3.00–3.25 h")
    room.scatter(times[13:15], disturbed[13:15], color="#bf4520", zorder=4)
    room.annotate("Door closes: 18.17 °C" if args.loss == 2.0 else "Door closes",
                  (times[13], disturbed[13]), xytext=(-18, -16),
                  textcoords="offset points", ha="right",
                  arrowprops={"arrowstyle": "-", "color": "#2d3142"})
    room.legend()
    room.set_ylabel("Room (°C)")
    heat.set_ylabel("Heater (kW)")
    heat.set_xlabel("Elapsed time (h)")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.save)
    else:
        plt.show()


if __name__ == "__main__":
    main()
