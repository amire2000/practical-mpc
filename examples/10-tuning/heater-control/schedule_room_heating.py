"""Compare room heating with and without advance weather and price forecasts."""

import argparse
from pathlib import Path

import do_mpc
import numpy as np

DT = 0.25  # hours
HORIZON = 8
SAMPLES = 24
LOW, HIGH = 19.0, 22.0
MAX_POWER = 5.0


# --8<-- [start:model]
def advance(temperature, power, outdoor):
    """Return the room temperature after one 15-minute interval."""
    heat_loss = 0.2 * (temperature - outdoor)  # kW
    return temperature + DT * (power - heat_loss) / 0.6


def conditions(sample):
    """Return outdoor temperature and price for a repeatable six-hour scenario."""
    if 8 <= sample < 16:
        return 4.0, 0.50
    return 12.0, 0.10
# --8<-- [end:model]


# --8<-- [start:forecast]
def build_controller(use_forecast):
    """Configure the cost, comfort bounds, and horizon data."""
    model = do_mpc.model.Model("discrete")
    temperature = model.set_variable("_x", "temperature")
    power = model.set_variable("_u", "power")
    outdoor = model.set_variable("_tvp", "outdoor")
    price = model.set_variable("_tvp", "price")
    model.set_rhs("temperature", advance(temperature, power, outdoor))
    model.setup()

    controller = do_mpc.controller.MPC(model)
    controller.settings.t_step = DT
    controller.settings.n_horizon = HORIZON
    controller.settings.use_terminal_bounds = True
    controller.settings.supress_ipopt_output()
    controller.set_objective(lterm=price * power * DT, mterm=0 * temperature)
    controller.set_rterm(power=0.0)
    controller.bounds["lower", "_x", "temperature"] = LOW
    controller.bounds["upper", "_x", "temperature"] = HIGH
    controller.bounds["lower", "_u", "power"] = 0.0
    controller.bounds["upper", "_u", "power"] = MAX_POWER

    template = controller.get_tvp_template()

    def tvp_fun(time):
        """Fill each horizon slot with forecast or current conditions."""
        sample = round(np.asarray(time).item() / DT)
        for offset in range(HORIZON + 1):
            weather_sample = sample + offset if use_forecast else sample
            outside, rate = conditions(weather_sample)
            template["_tvp", offset, "outdoor"] = outside
            template["_tvp", offset, "price"] = rate
        return template

    controller.set_tvp_fun(tvp_fun)
    controller.setup()
    return controller
# --8<-- [end:forecast]


# --8<-- [start:feedback]
def run(use_forecast, *, door_loss=0.0):
    """Apply first commands and measure cost using the actual conditions."""
    controller = build_controller(use_forecast)
    temperatures = [20.0]
    powers = []
    bill = 0.0
    controller.x0 = np.array([[temperatures[0]]])
    controller.set_initial_guess()
    for sample in range(SAMPLES):
        temperature = temperatures[-1]
        power = controller.make_step(np.array([[temperature]])).item()
        if not controller.solver_stats["success"]:
            status = controller.solver_stats["return_status"]
            raise RuntimeError(f"Solve failed at sample {sample}: {status}")
        if not np.isfinite(power) or not -1e-6 <= power <= MAX_POWER + 1e-6:
            raise RuntimeError(f"Invalid heater power at sample {sample}: {power}")
        power = min(MAX_POWER, max(0.0, power))
        outdoor, price = conditions(sample)
        powers.append(power)
        extra_loss = door_loss if sample == 12 else 0.0
        temperatures.append(advance(temperature, power - extra_loss, outdoor))
        bill += price * power * DT

    outside_samples = sum(not LOW - 1e-5 <= value <= HIGH + 1e-5
                          for value in temperatures[1:])
    return temperatures, powers, bill, outside_samples * DT * 60
# --8<-- [end:feedback]


def main():
    """Run both controllers and plot responses against the common scenario."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="Save the graph instead of displaying it.")
    args = parser.parse_args()

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, (room, heat, weather, tariff) = plt.subplots(
        4, 1, figsize=(8, 8), sharex=True, layout="constrained"
    )
    times = np.arange(SAMPLES + 1) * DT
    room.axhspan(LOW, HIGH, color="#2d3142", alpha=0.08, label="Comfort range")
    for forecast, label, color, style in [
        (False, "Hold current conditions", "#bf4520", "--"),
        (True, "Use forecast", "#215a81", "-"),
    ]:
        temperatures, powers, bill, outside_minutes = run(forecast)
        print(f"{label}: ${bill:.3f}, {outside_minutes:.0f} sampled minutes outside comfort")
        room.plot(times, temperatures, style, color=color, label=label)
        heat.stairs(powers, times, baseline=None, color=color, linestyle=style)

    outdoor, price = zip(*(conditions(sample) for sample in range(SAMPLES)))
    weather.stairs(outdoor, times, baseline=None, color="#2d3142")
    tariff.stairs(price, times, baseline=None, color="#2d3142")
    room.legend()
    room.set_ylabel("Room (°C)")
    heat.set_ylabel("Heater (kW)")
    weather.set_ylabel("Outdoor (°C)")
    tariff.set_ylabel("Price ($/kWh)")
    tariff.set_xlabel("Elapsed time (h)")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.save)
    else:
        plt.show()


if __name__ == "__main__":
    main()
