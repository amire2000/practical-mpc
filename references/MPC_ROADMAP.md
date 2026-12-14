# Learning MPC in Python — from PID to a simulated quadcopter

**Goal** — Build a controller that predicts motion, respects physical limits and tracks a smooth reference in simulation. Explain when MPC improves on PID and linear quadratic regulation (LQR), and measure the computational cost.

**Starting point** — Familiarity with PID and Python. Plan for about one hour per day over 16 weeks. Treat the schedule as a guide. Move on when you can explain the experiment and reproduce its result.

**Status** — Planning complete. Implementation starts with Module 01. Check the repository for existing work before creating files.

## Codex handoff

Copy this prompt into Codex with this file in the project root.

> Read MPC_ROADMAP.md and the repository instructions. Implement Module 01 only. Use the existing uv project if present. Write the lesson, runnable Python example and focused tests described below. Run the example headlessly, inspect its output and run the tests. Document the commands, measured results and next exercise in README.md. Leave later modules for future sessions.

### First task — when should a heater switch off?

1. Simulate a room with ambient temperature 20 °C, initial temperature 20 °C, a 30 °C setpoint and heater fraction u between 0 and 1. Assume full power raises the equilibrium temperature by 20 °C. Use a 100 s time constant, 1 s sampling and a 600 s simulation.
2. Derive the exact sampled update for a command held constant over one step. With a = exp(−1/100), use T_next = 20 + a(T − 20) + (1 − a)20u. Calculate the first full-power step by hand. It should give about 20.199 °C.
3. Implement a PID baseline with saturation and anti-windup. Compare it with a simple predictor that tries heater fractions 0, 0.1, …, 1.0. Hold each candidate constant over a 20-step prediction, sum squared temperature errors and apply the first action of the best candidate. Repeat every second. This restricted search introduces receding-horizon control. Module 06 will optimize a full sequence.
4. Plot temperature with the reference, heater power, and several candidate predictions at one selected time. Label axes and units. Compare horizons of 5, 20 and 60 seconds. Explain any early power reduction.
5. Check that zero power preserves ambient temperature, half power maintains 30 °C, and all applied commands stay in bounds. Report tracking RMSE and peak overshoot for each run. Keep the same plant and starting conditions throughout.

Suggested commands once the example exists in a uv project with the package installed locally.

```bash
uv run python examples/01_temperature.py --save outputs/01_temperature.png
uv run pytest -q
uv run ruff check .
```

## How MPC works

PID reacts to present, accumulated and changing error. MPC uses a model to evaluate future actions. At every sampling instant it solves a finite-horizon problem, applies the first command and measures the resulting state.

```mermaid
flowchart TD
    R[Reference trajectory] --> O[Optimize the command sequence]
    C[Input and state limits] --> O
    S[Measured or estimated state] --> O
    O --> M[Predict future states]
    M --> J[Evaluate tracking and effort]
    J --> O
    O --> U[Apply the first command]
    U --> P[Advance the simulator one step]
    P --> S
```

The prediction horizon N specifies how many future steps the model evaluates. Its duration is N times the sample period. The control horizon specifies how many independent future moves the optimizer can choose. Start with equal horizons in the full MPC implementation.

## Course schedule and milestones

| Week | Module | Experiment and completion check |
|---|---|---|
| 1 | 01 · PID to prediction | Run the heater experiment and explain the effect of horizon length. |
| 2 | 02 · Mathematics | Plot a quadratic cost, calculate its gradient and verify the minimum numerically. |
| 2–3 | 03 · State space and LQR | Model a moving mass and a mass-spring-damper. Compare Euler and exact sampling. Implement discrete LQR. |
| 4 | 04 · Prediction | Roll out several force sequences. Verify that recursive and stacked matrix predictions agree. |
| 5 | 05 · Optimization | Compare grid search, SciPy and CVXPY on a small quadratic problem with a known optimum. |
| 6 | 06 · Linear MPC | Optimize a full sequence for the moving mass. Compare PID, LQR and MPC using identical initial conditions. |
| 7 | 07 · Constraints | Add force, velocity and force-change limits. Transfer the same ideas to a DC motor with voltage limits. |
| 8 | 08 · Multiple inputs and outputs | Track a line, circle and figure eight with a 2D point mass. Compare independent loops with a joint optimizer. |
| 9 | 09A · Nonlinear dynamics | Linearize an inverted pendulum near upright. Measure where the linear prediction loses accuracy. |
| 10 | 09B · Nonlinear MPC | Use CasADi and IPOPT to follow a curved path with a differential-drive robot. Compare with local linear MPC. |
| 11 | 10 · State estimation | Estimate velocity from noisy position with a Kalman filter. Compare estimated-state and true-state feedback. |
| 12 | 11A · Vertical quadcopter | Model altitude and vertical speed. Verify hover equilibrium and recovery from a simulated disturbance. |
| 13 | 11B · Planar quadcopter | Model two positions, pitch and their rates. Explain why lateral motion affects altitude. |
| 14–15 | 11C · 3D quadcopter | Validate a six-degree-of-freedom NumPy model against PyBullet in hover and small perturbation tests. |
| 16 | 12 · Final benchmark | Compare PID, LQR and MPC on hover, smooth altitude changes, circles and figure eights. Publish plots and measurements. |

## Core implementation notes

### Modules 02–04 · Build one model you can verify by hand

Study vectors, matrix multiplication, transposes, quadratic forms, derivatives, eigenvalues and numerical integration as they appear in the experiments. Write down dimensions and units for each variable.

Start from continuous dynamics and sampled measurements.

$$
\dot{x}=Ax+Bu,\qquad y=Cx+Du,\qquad x_{k+1}=A_dx_k+B_du_k
$$

Here x is the state, u the input and y the measurement. A describes free motion, B maps the input into the dynamics, C selects measured quantities and D captures direct feedthrough.

Reuse the following moving mass through Module 07.

| Quantity | Value |
|---|---|
| Mass | 1 kg |
| Initial position and velocity | 0 m, 0 m/s |
| Goal position and velocity | 10 m, 0 m/s |
| Sample period | 0.1 s |
| Prediction horizon | 20 steps or 2 s |
| Force bounds | ±5 N |
| Optional velocity bound | ±2 m/s |
| Optional force change bound | ±1 N per sample |

With state ordered as position and velocity, and force held constant over each sample, Newton's law gives

$$
A_d=\begin{bmatrix}1&\Delta t\\0&1\end{bmatrix},
\qquad B_d=\begin{bmatrix}\Delta t^2/(2m)\\\Delta t/m\end{bmatrix}.
$$

From rest, 2 N for 0.1 s gives 0.01 m and 0.2 m/s. Use this as a regression test.

```python
import numpy as np


def predict(x0, controls, A, B):
    """Return N+1 states for controls shaped (N, number_of_inputs)."""
    x = np.asarray(x0, dtype=float).copy()
    states = [x]
    for u in controls:
        x = A @ x + B @ u
        states.append(x)
    return np.stack(states)
```

Plot actual position, predicted position, velocity and force. Mark the current time so the distinction between prediction and history is visible. Repeat with a slightly different simulated mass to expose model mismatch.

### Modules 05–07 · Turn predictions into decisions

Define state error e as state minus reference and input deviation v as command minus equilibrium command. Minimize

$$
J=\sum_{k=0}^{N-1}(e_k^T Q e_k+v_k^T R v_k)+e_N^T P e_N.
$$

- Q weights tracking errors. Vary position and velocity weights separately.
- R penalizes control effort relative to equilibrium. Penalize changes in command separately when smoothness matters.
- P weights the final prediction. Compare zero terminal cost with the discrete LQR Riccati solution.
- Use positive semidefinite Q and P and positive definite R for the standard convex linear formulation.

Derive the optimization variables and constraints on paper. Implement the formulation in CVXPY and solve with OSQP. Compare unconstrained MPC with LQR using the same weights and Riccati terminal cost. Their first commands should agree within solver tolerance for the same linear regulation problem.

Introduce one limit at a time. Include the previous applied force in the first rate constraint. Distinguish hard bounds from soft constraints with penalized slack. Record solver status and handle infeasible runs explicitly. A 2 s horizon with a 2 m/s speed limit covers at most 4 m, so requiring arrival at 10 m in the first horizon would make the problem infeasible.

### Modules 08–10 · Extend the same loop

- **2D point mass** — Use states [x, y, vx, vy] and inputs [Fx, Fy]. First verify that independent axes agree with the joint solution for separable costs and constraints. Then add a shared force budget such as |Fx| + |Fy| ≤ Fmax.
- **Nonlinear systems** — Replace the matrix update with a nonlinear function. Compare Euler and RK4 integration. Study Jacobians, operating points, automatic differentiation, multiple shooting, warm starts and local minima.
- **Estimation** — Separate plant truth, measurements and estimated state. Check observability. Vary measurement noise, process noise, bias and delay independently. Use fixed random seeds. Explore an extended Kalman filter and offset-free MPC after the linear baseline works.

### Modules 11–12 · Validate the simulated quadcopter

Start with a vertical model and explicitly account for the nonzero hover input. Progress to the planar model before introducing 3D rotations. Document world and body axes, gravity sign, units and rotation conventions. A 3D rigid body can use 12 local states with Euler angles or 13 stored values with a unit quaternion. Verify quaternion normalization if used.

Keep simulation physics, sensor sampling and controller periods separate. Begin with perfect state feedback, then repeat with noisy measurements, simulated wind and parameter mismatch. Compare the same reference and actuator bounds across controllers. Use linear LQR near its operating point and document where that approximation breaks down.

For the final report, include tracking RMSE, peak error, integrated squared input deviation, constraint violations, solver failures, median and 95th-percentile runtime, and missed control deadlines. Report overshoot and settling time for step responses. State the settling band and experiment duration.

## Python project organization

Use uv. For a new standalone repository, initialize with `uv init --package mpc-lab` and enter the generated directory. Keep existing project conventions when working in a repository.

| Stage | Dependencies to add |
|---|---|
| 01 | `uv add numpy matplotlib` and `uv add --dev pytest ruff` |
| 02–05 | `uv add scipy control` |
| 05–08 | `uv add cvxpy osqp` |
| 09 | `uv add casadi` for nonlinear modeling and IPOPT |
| 11 | `uv add pybullet` |
| Optional extension | Explore acados after measuring solver runtime |

Create directories as each lesson needs them.

```text
mpc-lab/
├── MPC_ROADMAP.md
├── README.md
├── pyproject.toml
├── docs/                 # Numbered Markdown lessons
├── src/mpc_lab/
│   ├── models/
│   ├── controllers/
│   ├── estimators/
│   ├── simulation/
│   └── visualization/
├── examples/             # One runnable entry point per experiment
├── experiments/          # Parameter sweeps and benchmarks
├── outputs/              # Generated plots and logs
└── tests/
```

## Repeatable lesson format

1. Pose a physical question and ask the learner to predict the outcome.
2. Draw the system and identify states, inputs, measurements and units.
3. Derive the equations and calculate one step by hand.
4. Implement the smallest runnable simulation and verify the hand calculation.
5. Change one parameter at a time and visualize the effect.
6. Explain the result, list limitations and provide a short exercise.
7. Record the run command, measured results and next lesson in the project README.

The final deliverable is a reproducible Python course and simulation benchmark. This roadmap describes planned work. Mark a lesson complete only after running its example and checking the result.
