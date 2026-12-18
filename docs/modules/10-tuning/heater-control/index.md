# Heater control

A heater adds energy to a metal block while the block loses heat to the room. A sensor measures the block temperature in °C. A controller can use that reading and a temperature target to choose heater power in watts. At zero power, a warm block cools toward room temperature.

![Temperature target enters the controller, which commands heater power. The block loses heat to the room and its measured temperature returns to the controller.](images/control-loop.svg)

Stage 1 uses a preset power schedule to show what the block does. Stage 2 uses the measured temperature to choose power and close the loop.

---

## Stages

1. [Predict temperature](01-predict-temperature.md). Run the heater, switch it off, and compare the temperature curves.
2. [Track a target with MPC](02-track-temperature.md). Change the prediction horizon and compare rise time, overshoot, and energy use.
3. [Schedule room heating](03-schedule-room-heating.md). Compare cost and time outside the comfort range with and without weather and electricity price forecasts.
4. [Recover from a door opening](04-door-disturbance.md). Measure the temperature drop and recovery after an unexpected heat loss.
5. [Compare solvers](05-compare-solvers.md). Compare CasADi with IPOPT, CasADi with OSQP, and CVXPY with OSQP on the same heater problem.

An optional extension adds wall temperature to explore how stored heat affects heating decisions.
