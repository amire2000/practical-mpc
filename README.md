# Practical Model Predictive Control with Python

A simulation-first course for Python programmers who know PID. Start by predicting how a ball moves along a line. The syllabus leads to a benchmark of PID and MPC on a simulated quadcopter.

## Preview the course

From this directory, with Python 3.11 or later and `uv` available, run

```bash
uv sync --locked
uv run mkdocs serve
```

Open <http://127.0.0.1:8000/>. Run `uv run mkdocs build --strict` to build the static site in `site/`.

- The [syllabus](docs/syllabus.md) tracks the 16 modules and optional labs. Modules 01–09 are runnable and 10–16 are planned.
- [Module 01 · Predict movement](docs/modules/01-predict-movement/index.md) is implemented.
- [Module 02 · Score trajectories](docs/modules/02-score-trajectories/index.md) compares position error and speed costs.
- [Module 03 · Prediction horizon](docs/modules/03-prediction-horizon/index.md), [Module 04 · Brute-force MPC](docs/modules/04-brute-force-mpc/index.md), and [Module 05 · Receding horizon](docs/modules/05-receding-horizon/index.md) build and run a feedback controller.
- [Module 06 · PID versus MPC](docs/modules/06-pid-versus-mpc/index.md) benchmarks both controllers on the same ball.
- [Module 07 · Constraints](docs/modules/07-constraints/index.md) filters predicted paths by a hard speed limit.
- [Module 08 · Build a ball controller with an MPC library](docs/modules/08-mpc-library/index.md) configures and runs do-mpc on the same ball.
- The [practical reference](references/PRACTICAL_MPC.md) includes the first experiments. The [longer roadmap](references/MPC_ROADMAP.md) is archived separately.

## Reproduce Module 01

```bash
uv run pytest -q
uv run python examples/01-predict-movement/ball-on-a-line/predict_movement.py --save outputs/three-futures.png
```

Each trial starts at 0 m and 2 m/s and uses five 0.2 s steps. Braking ends at 1 m and 0 m/s, coasting at 2 m and 2 m/s, and accelerating at 3 m and 4 m/s. All three remain short of the default 10 m marker.

Run the same example without `--save` for the interactive Matplotlib view. Move the marker to 1 m and compare arriving at rest with crossing at speed. See the [lab README](examples/01-predict-movement/ball-on-a-line/README.md) for the commands.

## Reproduce Module 02

```bash
uv run python examples/02-score-trajectories/ball-cost/score_trajectories.py --save outputs/trajectory-scores.png
uv run python examples/02-score-trajectories/ball-cost/score_trajectories.py --speed-weight 0 --save outputs/trajectory-position-only.png
```

Braking has the cheapest prediction with the default speed weight of 0.5. Coasting wins when the speed weight is zero. Try 0.05 and 0.10 to narrow down where the ranking changes.

## Reproduce Modules 03–05

```bash
uv run python examples/03-prediction-horizon/horizon-comparison/compare_horizons.py --save outputs/horizons.png
uv run python examples/04-brute-force-mpc/sequence-search/search_commands.py --save outputs/sequence-search.png
uv run python examples/05-receding-horizon/push-recovery/replan_after_push.py --save outputs/replanning.png
```

The one-, two-, and four-second coasting predictions end at 2, 4, and 8 m. The sequence search evaluates 243 plans. In closed loop, a +2 m/s push at 1.6 s changes the next command from +2 to −2 m/s². Omit `--save` in Module 05 to animate the executed path and the forecast.

## Reproduce Module 06

```bash
uv run python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --save outputs/controller-benchmark.png
uv run python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --push 2 --save outputs/controller-benchmark-push.png
```

The benchmark prints sampled overshoot, final position error, settling time and median decision latency. Both controllers use the same plant, sampling and acceleration bounds.

## Reproduce Module 07

```bash
uv run --locked python examples/07-constraints/speed-limit/constrain_speed.py --save outputs/speed-constraint.png
uv run --locked python examples/07-constraints/speed-limit/constrain_speed.py --speed-limit 1 --save outputs/no-feasible-plan.png
```

The first run selects the cheapest of 171 feasible plans. The second run rejects all 243 plans and applies one bounded braking command.
