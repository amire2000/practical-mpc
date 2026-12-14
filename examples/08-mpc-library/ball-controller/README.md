# Build a ball controller with do-mpc

Use Python 3.11 or later and uv. From the repository root, run

```bash
uv sync --locked --extra mpc
.venv/bin/python examples/08-mpc-library/ball-controller/control_ball.py --save outputs/ball-mpc.png
.venv/bin/python examples/08-mpc-library/ball-controller/control_ball.py --speed-limit 1.5 --save outputs/ball-mpc-slow.png
```

On Windows, use `.venv\Scripts\python.exe`. Omit `--save` to open a Matplotlib window with a desktop GUI backend.

The default do-mpc run reaches a peak speed of 2.000 m/s and finishes 0.003 m from the marker at 0.003 m/s. With the tighter speed cap it peaks at 1.500 m/s and finishes 0.012 m from the marker. The Module 05 search peaks at 4.000 m/s in both runs. Each PNG plots position, signed velocity and applied acceleration over 10 seconds.

The lab uses noiseless simulated measurements and starts at rest. A failed solve ends the run with its sample number. do-mpc may print import warnings about unused optional features, and CasADi may report a NumPy compatibility warning.
