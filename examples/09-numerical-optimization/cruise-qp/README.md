# Cruise solver comparison with CVXPY and OSQP

This optional lab freezes one cruise decision at a 20 m gap, 15 m/s ego speed, 12 m/s lead speed and previous acceleration of −0.4 m/s². Both solvers use 12 samples of 0.25 s, acceleration bounds of −4 to +2 m/s² and a command-change weight of 12.

Use Python 3.11 or later through the course `.venv`. Run these commands from the repository root.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/cruise-qp/compare_cruise_solvers.py --save outputs/module09-qp.svg
```

The graph should show overlapping predicted gaps and commands. Both solvers chose −1.5711 m/s² first, with zero reported bound violation. The script also prints median decision time for each solver. Timing depends on your machine and library versions.

The graph is saved to `outputs/module09-qp.svg`. Omit `--save` to show it interactively. The lab uses an idealized simulation and a fixed benchmark scenario.
