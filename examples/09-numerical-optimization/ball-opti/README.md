# Ball optimization with CasADi

The ball starts at 0 m and 0 m/s. Its target is 10 m. You can command between −2 and +2 m/s² and the ball must stay within ±2 m/s. Make one decision over five samples of 0.2 s, a 1 s horizon. Expect the controller to accelerate toward the target while choosing a gentler final command to limit the speed penalty.

Use Python 3.11 or later through the course `.venv`. Run these commands from the repository root.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/ball-opti/solve_ball.py --save outputs/module09-ball.svg
```

Expect both lines to overlap in the graph. The first command should be about +2 m/s². Both plans report a five-state cost of 461.9468. Read accelerations at the start of each interval and predicted states at its end.

The graph is saved to `outputs/module09-ball.svg`. Omit `--save` to show it interactively. The lab uses an idealized simulation and a fixed benchmark scenario.
