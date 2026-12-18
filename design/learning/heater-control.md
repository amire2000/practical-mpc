# Module 10 heater control

2026-12-17 · Stage 1 approved for implementation

A metal block introduces heat storage and passive cooling before learners tune an MPC controller or schedule room heating.

- Use one temperature state, constant room temperature and linear heat loss. Use a one-second Euler step with a thermal capacity of 100 J/K and heat-loss coefficient of 1 W/K.
- Run a preset power schedule in Stage 1. Match the Python and browser predictions. Introduce feedback in Stage 2.
- Give each Module 10 exercise its own folder. Keep later heater stages in separate pages within the heater exercise.

[Heater overview](../../docs/modules/10-tuning/heater-control/index.md) · [Python example](../../examples/10-tuning/heater-control/README.md)

## Stage 2 revision · 2026-12-17

Compare five- and thirty-second horizons with a shared one-second heat balance, 32 °C target and 0–40 W power limit. Keep the temperature tracking and power-change weights fixed. Start both runs at room temperature with the heater off. Record temperature and applied power after each solve. The [Stage 2 lesson](../../docs/modules/10-tuning/heater-control/02-track-temperature.md) uses the existing feedback diagram and adds a graph generated from both runs.

## Stage 3 revision · 2026-12-17

Compare two matched room controllers over a six-hour synthetic cold spell and price event. Both know current weather and price. Only one sees their future values. Use hard comfort bounds, an electricity-cost objective, and a two-hour horizon. The [Stage 3 lesson](../../docs/modules/10-tuning/heater-control/03-schedule-room-heating.md) plots measured temperature, applied power, and the common weather and price schedule.

## Stages 4–5 revision · 2026-12-17

[Stage 4](../../docs/modules/10-tuning/heater-control/04-door-disturbance.md) adds a one-sample, 2 kW disturbance only to the simulated room at hour 3. [Stage 5](../../docs/modules/10-tuning/heater-control/05-compare-solvers.md) keeps the Stage 2 optimization fixed and compares CasADi with IPOPT and OSQP at three matched snapshots.

### Stage 5 comparison extension · 2026-12-17

Add CVXPY with OSQP to the existing benchmark. Keep the model, objective, and constraints identical. Compare both OSQP interfaces as well as the two CasADi backends. Timings cover the Python solve call and can include interface overhead.
