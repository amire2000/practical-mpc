"""Solve a bounded horizon with IPOPT and save reproducible lab plots."""

import argparse
from pathlib import Path

import casadi as ca


def lab_args(description):
    """Accept an optional output path or show the graph interactively."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--save", type=Path, help="Save the graph instead of opening a window")
    return parser.parse_args()


def configure_ipopt(problem):
    """Select IPOPT and suppress its routine iteration log."""
    problem.solver("ipopt", {"print_time": False}, {"print_level": 0, "sb": "yes"})


def bound(problem, values, lower, upper):
    """Apply the same lower and upper limits to all scalar expressions."""
    problem.subject_to(problem.bounded(lower, ca.vertcat(*values), upper))


def plot_series(path, panels):
    """Plot labeled time series in aligned panels and save or show them."""
    import matplotlib

    if path:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(len(panels), sharex=True, squeeze=False,
                               figsize=(8, 2.45 * len(panels)), layout="constrained")
    for axis, (ylabel, series) in zip(axes.flat, panels):
        for index, (label, time, values) in enumerate(series):
            axis.plot(time, values, label=label, color=["#bf4520", "#2d3142", "#566857"][index],
                      linestyle=["-", "--", ":"][index], marker=["o", "x", None][index],
                      markersize=3, markevery=max(1, len(time) // 10))
        axis.set_ylabel(ylabel)
        axis.grid(alpha=0.22)
        axis.legend()
    axes[-1, 0].set_xlabel("Time (s)")
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(path)
    else:
        plt.show()
    plt.close(figure)
