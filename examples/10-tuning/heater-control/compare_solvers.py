"""Solve the same heater MPC problem with IPOPT and OSQP."""

import argparse
from pathlib import Path
from statistics import median
from time import perf_counter

import casadi as ca
import cvxpy as cp
import numpy as np

from predict_temperature import advance
from track_temperature import TARGET

HORIZON = 30


# --8<-- [start:problem]
def build_problem(solver):
    """Build a common MPC objective and constraints with the selected backend."""
    problem = ca.Opti("conic") if solver == "osqp" else ca.Opti()
    power = problem.variable(HORIZON)
    temperature = problem.variable(HORIZON + 1)
    start = problem.parameter()
    previous_power = problem.parameter()

    problem.subject_to(temperature[0] == start)
    problem.subject_to(temperature[1:] == advance(temperature[:-1], power))
    problem.subject_to(problem.bounded(0, power, 40))
    changes = power - ca.vertcat(previous_power, power[:-1])
    cost = ca.sumsqr(temperature - TARGET) + 0.1 * ca.sumsqr(changes)
    problem.minimize(cost)
    if solver == "osqp":
        problem.solver(solver, {"osqp": {"verbose": False, "eps_abs": 1e-8,
                                         "eps_rel": 1e-8, "max_iter": 20000}})
    else:
        problem.solver(solver, {"print_time": False}, {"print_level": 0})
    return problem, power, temperature, start, previous_power, cost
# --8<-- [end:problem]


# --8<-- [start:cvxpy]
def build_cvxpy_problem():
    """Express the same heater problem as a parameterized convex program."""
    power = cp.Variable(HORIZON)
    temperature = cp.Variable(HORIZON + 1)
    start = cp.Parameter()
    previous_power = cp.Parameter()

    changes = power - cp.hstack([previous_power, power[:-1]])
    cost = cp.sum_squares(temperature - TARGET) + 0.1 * cp.sum_squares(changes)
    constraints = [
        temperature[0] == start,
        temperature[1:] == advance(temperature[:-1], power),
        power >= 0,
        power <= 40,
    ]
    problem = cp.Problem(cp.Minimize(cost), constraints)
    return problem, power, temperature, start, previous_power, cost
# --8<-- [end:cvxpy]


def measure(model, starting_temperature, last_power):
    """Return trajectories, objective, residual, and median solve time."""
    problem, power, temperature, start, previous_power, cost = model
    is_cvxpy = isinstance(problem, cp.Problem)
    if is_cvxpy:
        # --8<-- [start:cvxpy-solve]
        start.value = starting_temperature
        previous_power.value = last_power
        options = dict(solver=cp.OSQP, warm_start=False, eps_abs=1e-8,
                       eps_rel=1e-8, max_iter=20000)
        problem.solve(**options)
        # --8<-- [end:cvxpy-solve]
    else:
        problem.set_value(start, starting_temperature)
        problem.set_value(previous_power, last_power)
        problem.set_initial(power, last_power)
        problem.set_initial(temperature, starting_temperature)
        problem.solve()
    times = []
    for _ in range(7):
        begin = perf_counter()
        if is_cvxpy:
            problem.solve(**options)
        else:
            solution = problem.solve()
        times.append(perf_counter() - begin)
    if is_cvxpy:
        if problem.status != cp.OPTIMAL:
            raise RuntimeError(f"CVXPY solve failed: {problem.status}")
        commands, states, objective = power.value, temperature.value, cost.value
    else:
        commands, states, objective = solution.value(power), solution.value(temperature), solution.value(cost)
    violation = max(0, -commands.min(), commands.max() - 40,
                    abs(states[0] - starting_temperature),
                    np.max(np.abs(states[1:] - advance(states[:-1], commands))))
    return commands, states, objective, violation, median(times) * 1000


def main():
    """Benchmark cold, approaching-target, and steady heater snapshots."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()

    import matplotlib

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    models = [
        ("CasADi + IPOPT", build_problem("ipopt"), "#215a81", "-"),
        ("CasADi + OSQP", build_problem("osqp"), "#bf4520", "--"),
        ("CVXPY + OSQP", build_cvxpy_problem(), "#28776c", ":"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(11, 5), sharex=True,
                             sharey="row", layout="constrained")
    for col, (label, start, last_power) in enumerate([
        ("Cold start", 20, 0), ("Approaching target", 31, 30), ("At target", 32, 12)
    ]):
        results = []
        for solver, model, color, style in models:
            powers, states, cost, violation, milliseconds = measure(model, start, last_power)
            print(f"{label} {solver}: first {powers[0]:.3f} W | cost {cost:.4f}"
                  f" | violation {violation:.2e} | median {milliseconds:.2f} ms")
            assert violation < 1e-4
            results.append((powers[0], cost))
            axes[0, col].plot(states, style, color=color, label=solver)
            axes[1, col].stairs(powers, range(HORIZON + 1), baseline=None,
                                color=color, linestyle=style)
        assert np.allclose(results, results[0], atol=0.02, rtol=1e-5)
        axes[0, col].set_title(label)
        axes[1, col].set_xlabel("Prediction time (s)")
    axes[0, 0].set_ylabel("Temperature (°C)")
    axes[1, 0].set_ylabel("Heater power (W)")
    axes[0, 0].legend()
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.save)
    else:
        plt.show()


if __name__ == "__main__":
    main()
