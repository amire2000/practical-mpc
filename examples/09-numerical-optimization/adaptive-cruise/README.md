# Adaptive cruise control

Two simulated cars start at 15 m/s with 23 m between their bumpers. The lead car brakes at 2 m/s² from 3 s to 6 s. The following car can command −4 to +2 m/s². It should slow down as the gap shrinks. This is a simulation of longitudinal control with perfect measurements.

Use Python 3.11 or later through the course `.venv`. Run these commands from the repository root.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/adaptive-cruise/follow_car.py --save outputs/module09-cruise.svg
```

Read the minimum measured gap from the terminal and compare the acceleration curves. Increasing the change weight from 0.2 to 12 reduced the largest acceleration jump from 0.37 to 0.28 m/s². The minimum measured gap fell from 15.80 to 15.50 m. The first two panels compare each run with its own speed-dependent target.

The graph is saved to `outputs/module09-cruise.svg`. Omit `--save` to show it interactively. The lab uses an idealized simulation and a fixed benchmark scenario.
