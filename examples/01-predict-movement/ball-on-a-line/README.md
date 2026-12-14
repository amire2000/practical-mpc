# Ball on a line

From the course directory, install the dependencies using Python 3.11 or later and `uv`.

```bash
uv sync --locked
```

Open the interactive plot on a desktop with a Matplotlib GUI backend such as TkAgg. Move the **Marker (m)** slider to compare the same three trajectories against a different target.

```bash
.venv/bin/python examples/01-predict-movement/ball-on-a-line/predict_movement.py
```

On a machine without a display, generate a PNG and run the physics checks. Use `.venv\Scripts\python.exe` in place of `.venv/bin/python` on Windows.

```bash
.venv/bin/python examples/01-predict-movement/ball-on-a-line/predict_movement.py --save outputs/three-futures.png
.venv/bin/python examples/01-predict-movement/ball-on-a-line/predict_movement.py --target 1 --save outputs/marker-at-1m.png
.venv/bin/python -m pytest -q
```

Both runs print the same endpoints, because changing the marker leaves the three acceleration commands fixed. In order of braking, coasting and accelerating, the ball ends at 1, 2 and 3 m with velocities of 0, 2 and 4 m/s. The model assumes one-dimensional motion with no friction and a constant acceleration within each sample.
