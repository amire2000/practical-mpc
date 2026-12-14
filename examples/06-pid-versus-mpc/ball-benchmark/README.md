# Ball controller benchmark

Use Python 3.11 or later and run `uv sync --locked` from the course directory. Then run

```bash
.venv/bin/python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --save outputs/controller-benchmark.png
.venv/bin/python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --push 2 --save outputs/controller-benchmark-push.png
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python.exe`. Omit `--save` for a desktop plot with a Matplotlib GUI backend.

Both runs start at 0 m and 0 m/s and use a 10 m target, a 0.2 s sample time, and acceleration bounds of ±2 m/s². PID uses continuous acceleration within those bounds. MPC uses the three discrete actions from Module 05. Without a push, PID settles at 6.40 s and MPC settles at 5.60 s. With a +2 m/s push at 1.6 s, PID settles at 5.40 s and MPC finishes 0.12 m from the target, outside the position band.

The benchmark measures overshoot and settling at the sample times. Settling is evaluated through the end of the 10 s run. Median decision latency depends on the machine and Python runtime.
