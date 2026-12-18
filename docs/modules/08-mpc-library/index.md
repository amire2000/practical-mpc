# Build a ball controller with an MPC library

By the end, you will be able to

- Define the ball as a **[discrete model](#define-one-sample-of-motion)** in **[do-mpc](#choose-do-mpc)**.
- Use a **[stage cost](#configure-the-objective-and-bounds)** and **[terminal cost](#configure-the-objective-and-bounds)** to track the marker with **[hard bounds](#configure-the-objective-and-bounds)**.
- Use **[make_step()](#run-the-feedback-loop)** to run the controller from measured states and compare it with sequence search.

[Prerequisite · Constraints](../07-constraints/index.md)

---

## Recap the ball and its controller

The ball moves along one line. The goal is to reach the marker at **10 m** and stop there.

| Part | What it means in this example |
| --- | --- |
| **State** | Position in metres and signed velocity in metres per second. |
| **Command** | Acceleration in metres per second squared, held for 0.2 s. |
| **Motion model** | Given the current state and an acceleration, predict the state one sample later. Repeat this update to predict a full trajectory. |
| **Controller** | Use those predictions to choose an acceleration sequence that approaches the marker, slows down, and respects the acceleration and velocity bounds. |

The [one-step motion equations](#define-one-sample-of-motion) explain how the state changes. The [feedback loop](#run-the-feedback-loop) shows how the controller uses the model a sample at a time.

---

## Choose do-mpc

**do-mpc** is a Python library for building and running a model predictive controller. In Module 05, you generated a list of possible acceleration sequences and scored them yourself. Here you describe the same control problem to do-mpc. The solver can choose any acceleration between −2 and +2 m/s², including values between the three commands used in the earlier search.

### What you give do-mpc

| You define | In this example |
| --- | --- |
| **Motion model** | How position and velocity change during one 0.2 s sample at a given acceleration. |
| **Horizon** | Five future acceleration commands, covering one second. |
| **Objective** | Approach the 10 m marker and slow down. |
| **Bounds** | Keep acceleration and signed velocity within their allowed ranges. |

### What happens at setup and at each sample

1. **Set up once.** do-mpc connects copies of your one-step model across the horizon and adds the objective and bounds. CasADi represents these equations and supplies derivatives for IPOPT.
2. **Solve at each sample.** Pass the current position and velocity to `make_step()`. IPOPT solves for the acceleration sequence across the horizon. do-mpc returns the first acceleration.
3. **Apply and measure.** Your Python loop applies that acceleration to the simulated ball for 0.2 s. It reads the updated position and velocity and passes them to the next `make_step()` call.

For example, if `make_step()` returns 1.5 m/s², apply that acceleration for **one sample**. The next call starts from the updated state and can choose a different acceleration. [do-mpc getting-started guide](https://www.do-mpc.com/en/latest/getting_started.html)

---

## Define one sample of motion

The controller needs to know where the ball will be when the next measurement arrives. During each sample the command is held constant. The ball moves by the distance implied by its starting velocity, plus the extra displacement caused by acceleration. Its velocity changes by acceleration times the sample period.

With position $p_k$, signed velocity $v_k$, acceleration $a_k$ and sample period $\Delta t=0.2$ s, the **discrete model** gives the next state directly.

$$
p_{k+1}=p_k+v_k\Delta t+\tfrac12 a_k\Delta t^2,
\qquad v_{k+1}=v_k+a_k\Delta t
$$

Declare position and velocity as states with `"_x"` and acceleration as an input with `"_u"`. For a discrete model, `set_rhs()` receives each next-state expression. The demo reuses the Module 01 `simulate()` formula with symbolic variables to build those expressions.

```python
--8<-- "examples/08-mpc-library/ball-controller/control_ball.py:model"
```

<fieldset class="quiz" data-answer="1" data-explanation="The discrete model advances velocity by acceleration times the sample period.">
  <legend>What does set_rhs() receive for velocity in this discrete model?</legend>
  <label><input type="radio" name="mpc-08-model" value="1"> Velocity at the next sample.</label>
  <label><input type="radio" name="mpc-08-model" value="2"> Acceleration at the current sample.</label>
  <label><input type="radio" name="mpc-08-model" value="3"> The desired velocity at the marker.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Configure the objective and bounds

The controller looks five commands ahead, covering one second. It prefers predictions that reach toward the marker while slowing down. The **stage cost** scores states along the horizon and the **terminal cost** scores the final predicted state.

Use the same score at each of those states, $(p-10)^2+0.5v^2$. The stage cost at the measured state is fixed for all candidate plans. The remaining stage costs and the terminal cost account for the five future samples, as in Module 05. Setting `set_rterm(acceleration=0.0)` assigns zero weight to changes between successive commands.

**Hard bounds** restrict the solutions the solver can accept. Acceleration stays between −2 and +2 m/s² and signed velocity stays between −2 and +2 m/s by default. With `use_terminal_bounds`, the velocity bounds also apply at the last predicted state. [do-mpc controller API](https://www.do-mpc.com/en/latest/api/do_mpc.controller.MPC.html)

```python
--8<-- "examples/08-mpc-library/ball-controller/control_ball.py:controller"
```

<fieldset class="quiz" data-answer="2" data-explanation="The terminal cost scores the state after the last predicted command.">
  <legend>Which term scores the final predicted state?</legend>
  <label><input type="radio" name="mpc-08-cost" value="1"> The stage cost.</label>
  <label><input type="radio" name="mpc-08-cost" value="2"> The terminal cost.</label>
  <label><input type="radio" name="mpc-08-cost" value="3"> The input-change penalty.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

<fieldset class="quiz" data-answer="3" data-explanation="Speed is the magnitude of velocity. Bounds at −2 and +2 m/s limit motion in both directions.">
  <legend>How do you limit speed in either direction?</legend>
  <label><input type="radio" name="mpc-08-bounds" value="1"> Set only the upper velocity bound.</label>
  <label><input type="radio" name="mpc-08-bounds" value="2"> Increase the squared velocity weight.</label>
  <label><input type="radio" name="mpc-08-bounds" value="3"> Give signed velocity both a lower and an upper bound.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run the feedback loop

Pass a two-row column vector containing the latest position and velocity to `make_step()`. It solves the horizon problem and returns the first acceleration. Apply it for one sample, then pass the updated state back in. The demo checks solver success and the returned command before advancing the ball.

![The stop target enters do-mpc, which uses the motion model to plan. Its first acceleration goes to the simulated ball. The updated position and velocity return to do-mpc along the lower arrow.](images/ball-control-loop.svg)

The motion model runs inside the prediction for several future samples. The simulated ball advances by just one sample before feeding its updated state back to the controller.

### Worked first decision

The ball starts at rest at 0 m. Use the same controller as the full example and stop after one sample to see what changes.

1. Create a NumPy column with shape `(2, 1)`: position in metres on the first row and signed velocity in m/s on the second.
2. Set `x0` to that state and call `set_initial_guess()` to seed the first optimization.
3. Call `make_step(state)` to solve. Use `.item()` to extract the first acceleration in m/s² from its one-element result.
4. Check solver success and apply the command for one 0.2 s sample.

Run from the repository root after installing the course MPC dependencies with `uv sync --locked --extra mpc`.

```bash
PYTHONPATH=examples/08-mpc-library/ball-controller .venv/bin/python - <<'PY'
import numpy as np
from control_ball import DT, build_controller, simulate

state = np.array([[0.0], [0.0]])
controller = build_controller(speed_limit=2.0)
controller.x0 = state
controller.set_initial_guess()

acceleration = controller.make_step(state).item()
if not controller.solver_stats["success"]:
    raise RuntimeError(controller.solver_stats["return_status"])

position, velocity = simulate(*state[:, 0], acceleration, DT)
print(f"First acceleration: {acceleration:.3f} m/s²")
print(f"After {DT:.1f} s: position = {position:.3f} m, velocity = {velocity:.3f} m/s")
PY
```

```text
First acceleration: 2.000 m/s²
After 0.2 s: position = 0.040 m, velocity = 0.400 m/s
```

For the next decision, pass the updated position and velocity to `make_step()` on the same controller. The full example below repeats this loop and checks that each acceleration and updated velocity stays within bounds.

```python
--8<-- "examples/08-mpc-library/ball-controller/control_ball.py:feedback"
```

<fieldset class="quiz" data-answer="1" data-explanation="Replanning starts from the ball state after applying the first command for one sample.">
  <legend>What goes into make_step() on the second iteration?</legend>
  <label><input type="radio" name="mpc-08-feedback" value="1"> The updated measured position and velocity.</label>
  <label><input type="radio" name="mpc-08-feedback" value="2"> All five commands from the previous prediction.</label>
  <label><input type="radio" name="mpc-08-feedback" value="3"> The marker position and desired speed.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Compare both controllers

Run from the repository root.

```bash
uv sync --locked --extra mpc
.venv/bin/python examples/08-mpc-library/ball-controller/control_ball.py --save outputs/ball-mpc.png
```

![Three plots overlay position, signed velocity and applied acceleration. The do-mpc trace cruises near 2 m/s and the Module 05 trace peaks at 4 m/s. Both approach the 10 m marker.](images/controller-comparison.png)

Both runs start from rest with a target at 10 m. The Module 05 run uses zero push and its original three-command search with no speed cap. do-mpc uses continuous commands and a 2 m/s cap. Both differences affect the traces. After 10 seconds the do-mpc ball is 0.003 m from the marker and moving at 0.003 m/s. The search stops 0.080 m from the marker after peaking at 4.000 m/s.

---

## Exercise · Lower the speed cap

Predict what will happen to the cruise speed and the final position error, then run

```bash
.venv/bin/python examples/08-mpc-library/ball-controller/control_ball.py --speed-limit 1.5 --save outputs/ball-mpc-slow.png
```

??? success "Numerical check"
    The do-mpc ball peaks at 1.500 m/s and ends 0.012 m from the marker at 0.015 m/s. The slower cruise leaves less time to settle within the same 10-second run.

[Next · Module 09 Numerical optimization](../09-numerical-optimization/index.md)
