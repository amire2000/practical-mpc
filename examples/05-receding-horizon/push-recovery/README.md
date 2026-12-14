# Replan after a push

Use Python 3.11 or later and run `uv sync --locked` from the course directory. On a desktop with a Matplotlib GUI backend such as TkAgg, start the animation from that directory.

```bash
.venv/bin/python examples/05-receding-horizon/push-recovery/replan_after_push.py
```

To export a plot without a graphical display, or compare a run with no push, use

```bash
.venv/bin/python examples/05-receding-horizon/push-recovery/replan_after_push.py --save outputs/replanning.png
.venv/bin/python examples/05-receding-horizon/push-recovery/replan_after_push.py --push 0 --save outputs/replanning-no-push.png
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python.exe`. The default push at 1.6 s raises the ball's velocity from 3.20 to 5.20 m/s and changes the next command from +2 to −2 m/s². With the push, the ball stops at 9.88 m. With no push, it stops at 9.92 m. The simulation models the push as a single velocity jump and assumes exact state measurements.
