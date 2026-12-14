# Practical Model Predictive Control with Python

A visual, simulation-first course for a Python programmer familiar with PID. Start with a ball moving along a line. Finish by evaluating a simulated quadcopter in PyBullet. Learn each mathematical idea when it helps explain an observed behavior. LQR is optional.

Use the [syllabus](../docs/syllabus.md) for the current 16-module sequence, lab choices and readiness. The [roadmap](../docs/roadmap.md) summarizes the milestones.

## First experiment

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

## Teaching and tools

Follow the [practical teaching guidelines](../AGENTS.md#practical-teaching-philosophy). Start with the physical behavior, run the Python solution and explain the result. Introduce each library through the problem it solves. The [syllabus](../docs/syllabus.md#tools-and-prerequisites) lists the tools in order of use.

Keep each lesson reproducible. Record the command, parameters, plot and observation before moving on. The final deliverable is a simulation benchmark with tracking error, control effort, constraint violations and decision time.
