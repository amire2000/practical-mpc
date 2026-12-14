# Ball trajectory costs

Use Python 3.11 or later and run `uv sync --locked` in the course directory. Run the commands below from that same directory. On Windows, use `.venv\Scripts\python.exe` for `.venv/bin/python`.

```bash
.venv/bin/python examples/02-score-trajectories/ball-cost/score_trajectories.py --save outputs/trajectory-scores.png
.venv/bin/python examples/02-score-trajectories/ball-cost/score_trajectories.py --speed-weight 0 --save outputs/trajectory-position-only.png
.venv/bin/python -m pytest -q
```

Omit `--save` to display the plot in a Matplotlib window with a GUI backend such as TkAgg. With the default speed weight of 0.5, braking has the lowest cost at 5.4164. With a zero speed weight, coasting wins at 2.0500. The two PNGs show identical paths and different cost bars.

The marker is fixed at 1.5 m. The lab scores three constant accelerations over the same five 0.2 s samples. Keep the sample count and period fixed when comparing the totals.
