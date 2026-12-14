# Horizon comparison

Use Python 3.11 or later and run `uv sync --locked` from the course directory. From that directory, run

```bash
.venv/bin/python examples/03-prediction-horizon/horizon-comparison/compare_horizons.py --save outputs/horizons.png
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python.exe`. Omit `--save` for a desktop plot with a Matplotlib GUI backend. With a 0.2 s sample time, the one-, two-, and four-second predictions end at 2, 4, and 8 m. The lab uses one fixed coasting command to isolate the effect of horizon length.
