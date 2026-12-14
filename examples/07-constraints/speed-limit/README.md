# Add a speed limit to the ball search

Use Python 3.11 or later and run `uv sync --locked` from the course directory. Then run

```bash
.venv/bin/python examples/07-constraints/speed-limit/constrain_speed.py --save outputs/speed-constraint.png
.venv/bin/python examples/07-constraints/speed-limit/constrain_speed.py --speed-limit 1 --save outputs/no-feasible-plan.png
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python.exe`. Omit `--save` for a desktop plot with a Matplotlib GUI backend.

At 2 m/s, 171 plans are feasible and 72 are rejected. The selected command is +2 m/s², bringing the ball to exactly 2.00 m/s in the next sample. At 1 m/s, all plans are rejected and the one-step recovery command is −2 m/s². The ball still exceeds the tighter limit at 1.20 m/s after that sample.

The lab examines one controller decision. The full prediction assumes the ball follows a sequence of piecewise-constant accelerations with no disturbance. The recovery case records a single action before the next measurement.
