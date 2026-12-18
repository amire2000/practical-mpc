"""Predict a metal block's temperature during heating and cooling."""

# --8<-- [start:model]
def advance(temperature, heater_power):
    """Advance the shared heat balance by one second."""
    heat_loss = 1.0 * (temperature - 20.0)
    return temperature + (heater_power - heat_loss) / 100.0


def predict(power, heating_seconds):
    """Return one temperature per second, including the starting temperature."""
    temperatures = [20.0]
    for second in range(heating_seconds + 60):
        temperature = temperatures[-1]
        heater_power = power if second < heating_seconds else 0
        temperatures.append(advance(temperature, heater_power))
    return temperatures
# --8<-- [end:model]


if __name__ == "__main__":
    temperatures = predict(20, 60)
    assert round(temperatures[60], 1) == 29.1
    assert round(temperatures[-1], 1) == 25.0
    print(f"At switch-off: {temperatures[60]:.1f} °C")
    print(f"After cooling: {temperatures[-1]:.1f} °C")
