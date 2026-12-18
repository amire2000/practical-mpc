"""Compare two MPC horizons on the same simulated heated block."""

import argparse
import math
from pathlib import Path

import do_mpc
import numpy as np

from predict_temperature import advance

TARGET = 32.0
SAMPLES = 120


# --8<-- [start:model]
def build_model():
    """Register the Stage 1 heat balance as a discrete prediction model."""
    model = do_mpc.model.Model("discrete")
    temperature = model.set_variable("_x", "temperature")
    power = model.set_variable("_u", "power")
    model.set_rhs("temperature", advance(temperature, power))
    model.setup()
    return model
# --8<-- [end:model]


# --8<-- [start:controller]
def build_controller(horizon):
    """Set the prediction horizon, tracking cost, and heater limits."""
    model = build_model()
    controller = do_mpc.controller.MPC(model)
    controller.settings.t_step = 1.0
    controller.settings.n_horizon = horizon
    controller.settings.supress_ipopt_output()

    tracking_cost = (model.x["temperature"] - TARGET) ** 2
    controller.set_objective(lterm=tracking_cost, mterm=tracking_cost)
    controller.set_rterm(power=0.1)
    controller.bounds["lower", "_u", "power"] = 0.0
    controller.bounds["upper", "_u", "power"] = 40.0
    controller.setup()
    return controller
# --8<-- [end:controller]


# --8<-- [start:feedback]
def run(horizon):
    """Apply the first command at each sample and record both signals."""
    controller = build_controller(horizon)
    temperatures = [20.0]
    powers = []
    controller.x0 = np.array([[temperatures[0]]])
    controller.u0 = np.array([[0.0]])
    controller.set_initial_guess()

    for sample in range(SAMPLES):
        temperature = temperatures[-1]
        power = controller.make_step(np.array([[temperature]])).item()
        if not controller.solver_stats["success"]:
            status = controller.solver_stats["return_status"]
            raise RuntimeError(f"Solve failed at sample {sample}: {status}")
        if not math.isfinite(power) or not -1e-6 <= power <= 40.0 + 1e-6:
            raise RuntimeError(f"Invalid power at sample {sample}: {power}")

        power = min(40.0, max(0.0, power))
        powers.append(power)
        temperatures.append(advance(temperature, power))
    return temperatures, powers
# --8<-- [end:feedback]


def main():
    """Run both horizons, print measures, and plot temperature and power."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="Save the figure instead of opening it.")
    args = parser.parse_args()

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, (temperature_axis, power_axis) = plt.subplots(
        2, 1, sharex=True, figsize=(8, 5.5), layout="constrained"
    )
    temperature_axis.axhline(TARGET, color="#2d3142", linestyle=":", label="32 °C target")
    for horizon, color, style in [(5, "#bf4520", "--"), (30, "#215a81", "-")]:
        temperatures, powers = run(horizon)
        rise = next((t for t, value in enumerate(temperatures) if value >= TARGET - 0.5), None)
        rise_label = f"{rise} s" if rise is not None else "not reached"
        overshoot = max(0.0, max(temperatures) - TARGET)
        print(f"{horizon:2d} s horizon | rise {rise_label} | overshoot {overshoot:.2f} °C"
              f" | energy {sum(powers):.0f} J")
        temperature_axis.plot(temperatures, style, color=color, label=f"{horizon} s horizon")
        power_axis.stairs(powers, range(SAMPLES + 1), baseline=None, color=color, linestyle=style)

    temperature_axis.legend()
    temperature_axis.set_ylabel("Temperature (°C)")
    power_axis.set_ylabel("Heater power (W)")
    power_axis.set_xlabel("Elapsed time (s)")
    power_axis.set_ylim(-1, 42)
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save)
    else:
        plt.show()


if __name__ == "__main__":
    main()
