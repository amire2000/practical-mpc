# Ball solver comparison with SciPy

By the end, you will be able to

- Express the same ball problem with **[numerical functions](#prediction-and-objective)**.
- Use **[SLSQP](#solve-the-problem)** to compare a SciPy solution with Opti.

This optional lab starts the same 10 m ball problem at rest with the same 0.2 s sample period and ±2 limits for acceleration and speed. Expect SciPy and IPOPT to find the same plan to numerical tolerance.

---

## Prediction and objective

The solver passes a candidate acceleration array into Python. Roll it forward and return one numeric cost. For each predicted speed return its distance from both limits. For example, at +0.4 m/s the upper margin is `2 - 0.4 = 1.6` m/s and the lower margin is `2 + 0.4 = 2.4` m/s. A negative margin indicates a violation.

<fieldset class="quiz" data-answer="3" data-explanation="SLSQP expects every margin in this inequality function to be nonnegative.">
  <legend>What does a negative inequality margin mean?</legend>
  <label><input type="radio" name="mpc09-ball-scipy-0" value="1"> The optimizer is done</label>
  <label><input type="radio" name="mpc09-ball-scipy-0" value="2"> The command is braking</label>
  <label><input type="radio" name="mpc09-ball-scipy-0" value="3"> A constraint is violated</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Solve the problem

Use `from scipy.optimize import minimize` when the cost and constraints are already Python functions. `minimize` receives the objective, an initial guess of zero acceleration, five acceleration intervals and an inequality function. SLSQP expects every returned inequality margin to be nonnegative. It estimates derivatives numerically in this example. Read `result.x` after checking `result.success`. Use `result.message` to diagnose failure. The lab independently checks the speed and command bounds and compares with Opti.

```python
--8<-- "examples/09-numerical-optimization/ball-scipy/solve_ball_scipy.py:solve"
```

<fieldset class="quiz" data-answer="1" data-explanation="The solver is free to change the initial guess.">
  <legend>What does the zero array passed to minimize represent?</legend>
  <label><input type="radio" name="mpc09-ball-scipy-1" value="1"> The initial guess for acceleration</label>
  <label><input type="radio" name="mpc09-ball-scipy-1" value="2"> The target position</label>
  <label><input type="radio" name="mpc09-ball-scipy-1" value="3"> The mandatory final input</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run and read the graph

From the repository root, install the optimization extra and run the lab.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/ball-scipy/solve_ball_scipy.py --save outputs/module09-scipy.svg
```

The time series should overlap. Both solvers report about +2 m/s² as the first command and a future cost of 461.9468. The script also prints setup-and-solve time for each call, which depends on your machine.

![Ball solver comparison with SciPy results](images/scipy.svg)

<fieldset class="quiz" data-answer="2" data-explanation="The success flag reports whether the solver met its stopping conditions.">
  <legend>What should you inspect before using result.x?</legend>
  <label><input type="radio" name="mpc09-ball-scipy-2" value="1"> Only the shape of the vector</label>
  <label><input type="radio" name="mpc09-ball-scipy-2" value="2"> result.success</label>
  <label><input type="radio" name="mpc09-ball-scipy-2" value="3"> The plot file name</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise

Replace the zero initial guess with `np.full(BALL_STEPS, -1.0)`. Predict whether the optimizer will return a different plan.

??? success "Worked solution"
    Both guesses are feasible, and the cost and constraints form a convex problem. Run again with the negative initial guess. The returned commands should still agree with Opti within the comparison tolerance.

---

[Previous topic](adaptive-cruise.md) · [Next topic](cruise-qp.md)
