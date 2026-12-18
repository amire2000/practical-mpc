# Predict a heated block's temperature

Use the course Python environment. No additional packages are needed. From the repository root, run

```sh
.venv/bin/python examples/10-tuning/heater-control/predict_temperature.py
```

The default run reports 29.1 °C at switch-off and 25.0 °C after cooling. The simulation assumes constant room temperature and linear heat loss.

## Stage 2 · Compare MPC horizons

Use the course environment with do-mpc and Matplotlib installed. From the repository root, run

```sh
.venv/bin/python examples/10-tuning/heater-control/track_temperature.py --save outputs/module10-heater.svg
```

Expect approximately 1.54 °C overshoot with the 5 s horizon and 0.16 °C with the 30 s horizon. The graph shows temperature and applied power over 120 seconds. Both runs use the same model for prediction and simulation.

## Stage 3 · Schedule room heating

Use the same environment as Stage 2. From the repository root, run

```sh
.venv/bin/python examples/10-tuning/heater-control/schedule_room_heating.py --save outputs/module10-room.svg
```

Expect bills of about $3.507 with current conditions held and $2.911 with forecasts. Both runs record zero sampled minutes outside 19–22 °C. The forecast is a perfect synthetic schedule.

## Stage 4 · Door disturbance

```sh
.venv/bin/python examples/10-tuning/heater-control/door_disturbance.py --save outputs/module10-door.svg
```

The simulated room reaches about 18.17 °C and returns to the comfort band 15 minutes after the first low reading. The door heat loss is an illustrative assumption.

## Stage 5 · Compare solvers

```sh
.venv/bin/python examples/10-tuning/heater-control/compare_solvers.py --save outputs/module10-solvers.svg
```

Use the course environment with CasADi's IPOPT and OSQP plugins, CVXPY, and its OSQP dependency. The script checks agreement and feasibility, then reports median solve times from seven repetitions. Results apply to these snapshots and solver settings.
