# Command sequence search

Use Python 3.11 or later and run `uv sync --locked` from the course directory. From that directory, run

```bash
.venv/bin/python examples/04-brute-force-mpc/sequence-search/search_commands.py --save outputs/sequence-search.png
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python.exe`. Omit `--save` for a desktop plot with a Matplotlib GUI backend. The example evaluates 243 candidates. Five commands of +2 m/s² give the minimum cost of 461.9664 from rest at 0 m with a target of 10 m.

The exhaustive search grows exponentially with step count. Keep the search small for an interactive run.
