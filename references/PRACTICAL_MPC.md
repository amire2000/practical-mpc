# Practical Model Predictive Control with Python

A visual, simulation-first course for a Python programmer familiar with PID. Start with a ball moving along a line. Finish by evaluating a simulated quadcopter in PyBullet. Learn each mathematical idea when it helps explain an observed behavior. LQR is optional.

## Start here with Codex

> Read PRACTICAL_MPC.md and the repository instructions. Implement Module 01 in the existing uv project, or initialize one if needed. Write a short Markdown lesson, a runnable Python example and a focused physics test. Show three possible futures from the same starting state. Include an interactive view and a headless PNG export. Run the test and example, then document the commands and observations in README.md. Leave later modules for future sessions.

**First experiment** — A ball is rolling toward a marker at 10 m. It starts at 0 m moving at 2 m/s. What happens during the next second if it brakes, coasts or accelerates?

Use the simulate function below. Take five steps of 0.2 s. Restart from the same state for each trial. Plot position and velocity against time with units and a legend. Check the endpoints by hand.

| Acceleration | Final position | Final velocity |
|---|---:|---:|
| −2 m/s² | 1 m | 0 m/s |
| 0 m/s² | 2 m | 2 m/s |
| +2 m/s² | 3 m | 4 m/s |

**Exercise** — Move the marker to 1 m. Which option reaches it at rest? Explain why the answer changes if you only care about crossing the marker.

## The control loop

Imagine parking a car. You want to reach a position and stop there. A good controller must decide when to start braking.

1. Read position and velocity.
2. Generate possible sequences of future commands.
3. Simulate each sequence from the same current state.
4. Score the predicted outcomes and select the lowest-cost sequence.
5. Apply only its first command. Measure again and repeat.

This last step is the receding horizon principle. The controller can change its plan when a disturbance makes the previous prediction inaccurate.

## Roadmap

| Module | Build or explore | Check your understanding |
|---|---|---|
| 01 · Predict movement | Simulate a ball in one dimension. | Reproduce all three endpoints above. |
| 02 · Score trajectories | Add squared position error and weighted speed cost. | Compare passing the marker at speed with stopping just short. |
| 03 · Prediction horizon | Plot the same motion over 1, 2 and 4 seconds. | Explain how sample time and step count determine how far ahead you see. |
| 04 · Brute-force MPC | Enumerate five-step command sequences. | Identify the cheapest of 243 candidates and show its first command. |
| 05 · Receding horizon | Animate the loop and introduce a brief push. | Show the old prediction and the revised plan after the push. |
| 06 · PID versus MPC | Run both controllers on the same ball. | Compare overshoot, stopping error and computation time under identical limits. |
| 07 · Constraints | Limit acceleration and reject predictions that exceed a speed limit. | Mark rejected paths and handle the case where none are feasible. |
| 08 · Numerical optimization | Replace enumeration with scipy.optimize.minimize and continuous bounded actions. | Check solver success and compare cost and runtime. Continuous actions change the available choices. |
| 09 · Tuning | Vary position, speed and effort weights and horizon length. | Predict each change before running it. Record one tradeoff per experiment. |
| 10 · Two dimensions | Track a line, then a circle with a point mass. | Score against time-matched reference positions and velocities so movement along the path is rewarded. |
| 11 · State estimation | Add noisy position readings and estimate velocity. | Compare true, measured and estimated values using a fixed noise seed. |
| 12 · Nonlinear MPC | Simulate a differential-drive robot using speed and turn rate. | Explain why identical speed commands produce different paths at different headings. |
| 13 · Vertical quadcopter | Simulate altitude, vertical speed and gravity. | Verify hover before trying altitude changes. Penalize deviations from hover thrust. |
| 14 · Planar quadcopter | Introduce pitch and horizontal motion. | Plot how tilting changes the vertical component of thrust. |
| 15 · 3D quadcopter | Validate hover and smooth trajectory tracking in PyBullet. | Compare PID and MPC under the same initial conditions, disturbances and limits. |

## Reference implementation for Modules 01–05

Build this example incrementally. Start with simulate, add cost, then add the search. The closed-loop example starts from rest.

```python
from itertools import product


def simulate(position, velocity, acceleration, dt):
    position += velocity * dt + 0.5 * acceleration * dt**2
    velocity += acceleration * dt
    return position, velocity


def cost(position, velocity, target):
    return (target - position) ** 2 + 0.5 * velocity**2


def mpc(position, velocity, target, dt=0.2, horizon=5):
    actions = (-2, 0, 2)
    best_cost = float("inf")
    best_plan = None
    for commands in product(actions, repeat=horizon):
        p, v = position, velocity
        total = 0.0
        for acceleration in commands:
            p, v = simulate(p, v, acceleration, dt)
            total += cost(p, v, target)
        if total < best_cost:
            best_cost = total
            best_plan = commands
    return best_plan, best_cost


if __name__ == "__main__":
    p, v, target, dt = 0.0, 0.0, 10.0, 0.2
    for step in range(50):
        plan, score = mpc(p, v, target, dt)
        p, v = simulate(p, v, plan[0], dt)
        print(f"t={(step+1)*dt:.1f}  p={p:.3f}  v={v:.3f}  a={plan[0]}  cost={score:.3f}")
```

Each line shows the state after applying the command. The cost belongs to the plan selected before that step. The example assumes a positive horizon, constant acceleration within each step and no friction. With a small discrete action set the ball may stop slightly away from the marker. In the example run, the ball stopped at 9.92 m, leaving 0.08 m of error. Try changing the speed weight and report the residual error.

**Why switch solvers?** Three actions over five steps give 243 plans. Ten steps give 59,049. Measure how long a decision takes as the horizon grows. Keep the search small during live animation.

## Visual experiments

- Draw the ball, the red destination marker, gray candidate paths and the selected prediction as a dashed green line. Label the paths and distinguish history from prediction.
- Plot position, velocity, applied acceleration and predicted cost over time. Mark the current time. Use a fixed horizon when comparing cumulative costs directly.
- Add sliders progressively for horizon, position weight, velocity weight, effort weight, acceleration limit and playback speed. Keep playback speed independent of the physics time step.
- For the PID comparison, give both controllers the same sampling period, initial state and acceleration bounds. Record whether MPC commands are discrete or continuous. Define a stopping tolerance for both position and speed before measuring settling time.

## Tools and mathematics

| When | Python tools | Concepts |
|---|---|---|
| First simulations | Pure Python, Matplotlib and widgets | Position, speed, acceleration, seconds and units |
| Scoring and tuning | NumPy and Matplotlib | Squared error and weighted sums |
| Continuous optimization | SciPy | Decision variables, bounds and feasible solutions |
| Robot simulation | CasADi when useful | Vectors, orientation and nonlinear prediction |
| Final project | PyBullet | Coordinate frames and simulation timing |

Use uv to add dependencies as needed. Start with `uv add matplotlib` and `uv add --dev pytest`. Introduce matrices and state-space notation once they simplify a working example. Revisit LQR, quadratic programming and Jacobians when useful. Riccati derivations and formal stability proofs can wait.

## Lesson template

1. Pose a physical problem.
2. Ask how a human would solve it.
3. Visualize the expected behavior.
4. Implement the smallest runnable example.
5. Change one parameter at a time.
6. Explain what changed and why.
7. Introduce only the mathematics needed to explain the result.
8. End with an exercise and a numerical check.

Keep each lesson reproducible. Record the command, parameters, plot and observation before moving on. The final deliverable is a simulation benchmark with tracking error, control effort, constraint violations and decision time.
