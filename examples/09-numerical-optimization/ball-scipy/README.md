# Ball solver comparison with SciPy

This optional lab starts the same 10 m ball problem at rest with the same 0.2 s sample period and ±2 limits for acceleration and speed. Expect SciPy and IPOPT to find the same plan to numerical tolerance.

Use Python 3.11 or later through the course `.venv`. Run these commands from the repository root.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/ball-scipy/solve_ball_scipy.py --save outputs/module09-scipy.svg
```

The time series should overlap. Both solvers report about +2 m/s² as the first command and a future cost of 461.9468. The script also prints setup-and-solve time for each call, which depends on your machine.

The graph is saved to `outputs/module09-scipy.svg`. Omit `--save` to show it interactively. The lab uses an idealized simulation and a fixed benchmark scenario.
