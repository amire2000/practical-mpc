# Adaptive cruise control

By the end, you will be able to

- Predict the **[following gap](#prediction-and-objective)** when the lead car slows.
- Replan using a **[command-change penalty](#solve-the-problem)** and compare two weights.

Two simulated cars start at 15 m/s with 23 m between their bumpers. The lead car brakes at 2 m/s² from 3 s to 6 s. The following car can command −4 to +2 m/s². It should slow down as the gap shrinks. This is a simulation of longitudinal control with perfect measurements.

---

## Prediction and objective

The desired gap is 5 m plus 1.2 seconds times the following car’s speed. At 15 m/s that gives 23 m. If the lead speed is 12 m/s and the following car holds 15 m/s, the gap shrinks by `0.25 * (12 - 15) = -0.75` m over one sample. The predictor uses the measured lead speed as a constant for its 12 future samples, a 3 s horizon. The simulator applies the lead car’s actual braking separately.

![The measured gap and speeds feed a solver, and the first command advances the simulated cars.](images/cruise-feedback.svg)

```python
--8<-- "examples/09-numerical-optimization/models.py:cruise"
```

<fieldset class="quiz" data-answer="2" data-explanation="Only the simulator knows when the lead car brakes.">
  <legend>What does the predictor assume about lead speed?</legend>
  <label><input type="radio" name="mpc09-adaptive-cruise-0" value="1"> It knows the future braking schedule</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-0" value="2"> It holds the measured value over the horizon</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-0" value="3"> It sets the lead speed to zero</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Solve the problem

The objective sums squared gap error, a small acceleration effort cost and a weighted squared acceleration change. For the first change, compare the first candidate command to the previous applied command. A change from 0 to −2 m/s² contributes `12 * (-2 - 0)**2 = 48` at weight 12. CasADi’s `parameter(4)` provides the measured gap, both speeds and previous command. `set_value` updates those measurements each sample. Apply `solve(measurements)[0]` and repeat. A solver exception ends the experiment. The model keeps ego speed nonnegative. The desired gap enters the cost as a target, so this example provides no collision-avoidance guarantee.

```python
--8<-- "examples/09-numerical-optimization/adaptive-cruise/follow_car.py:solve"
```

The simulator uses the same update for the following car. During braking it also subtracts the distance the lead car loses relative to its constant-speed prediction. For the first braking sample this correction is `0.5 * 0.25**2 * (-2) = -0.0625` m.

```python
--8<-- "examples/09-numerical-optimization/adaptive-cruise/follow_car.py:simulate"
```

<fieldset class="quiz" data-answer="3" data-explanation="The standstill distance plus speed times headway is 23 m.">
  <legend>What sets the target gap at 15 m/s?</legend>
  <label><input type="radio" name="mpc09-adaptive-cruise-1" value="1"> 1.2 m plus 5 s times 15 m/s</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-1" value="2"> 5 m at every speed</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-1" value="3"> 5 m plus 1.2 s times 15 m/s</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run and read the graph

From the repository root, install the optimization extra and run the lab.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/adaptive-cruise/follow_car.py --save outputs/module09-cruise.svg
```

Read the minimum measured gap from the terminal and compare the acceleration curves. Increasing the change weight from 0.2 to 12 reduced the largest acceleration jump from 0.37 to 0.28 m/s². The minimum measured gap fell from 15.80 to 15.50 m. The first two panels compare each run with its own speed-dependent target.

![Adaptive cruise control results](images/cruise.svg)

<fieldset class="quiz" data-answer="1" data-explanation="The controller applies the first command and replans after measuring again.">
  <legend>Which acceleration is sent to the simulator?</legend>
  <label><input type="radio" name="mpc09-adaptive-cruise-2" value="1"> The first command</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-2" value="2"> The last command</label>
  <label><input type="radio" name="mpc09-adaptive-cruise-2" value="3"> The mean of the plan</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise

Predict how lowering the larger change weight from 12 to 0.2 will affect the two curves. Run the comparison with the two weights equal.

??? success "Worked solution"
    Change `(0.2, 12.0)` to `(0.2, 0.2)` in `main`. Both simulations use the same objective and disturbance, so their curves and printed metrics coincide.

---

[Previous topic](ball-opti.md) · [Next topic](ball-scipy.md)
