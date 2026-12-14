# Ball optimization with CasADi

By the end, you will be able to

- Build a **[prediction and objective](#prediction-and-objective)** from the Module 08 ball model.
- Use **[Opti and IPOPT](#solve-the-problem)** to compute a continuous acceleration plan.
- Compare the first acceleration and the future cost with do-mpc.

The ball starts at 0 m and 0 m/s. Its target is 10 m. You can command between −2 and +2 m/s² and the ball must stay within ±2 m/s. Make one decision over five samples of 0.2 s, a 1 s horizon. Expect the controller to accelerate toward the target while choosing a gentler final command to limit the speed penalty.

---

## Prediction and objective

For each sample, apply the same constant-acceleration update as Module 01. If the first command is 2 m/s², the ball travels 0.04 m and leaves that sample at 0.4 m/s. Its first cost contribution is `(0.04 - 10)**2 + 0.5 * 0.4**2 = 99.2816`. Sum this position and speed cost over the five future states. Module 08 also includes the initial cost of 100, which is fixed for this decision. Recompute both plans’ scores over the five future states so their reported costs are comparable.

![Candidate commands produce predicted states. Cost and bounds determine the selected plan.](images/ball-formulation.svg)

```python
--8<-- "examples/09-numerical-optimization/models.py:ball"
```

<fieldset class="quiz" data-answer="1" data-explanation="The five accelerations determine the predicted states through the motion model.">
  <legend>Which quantities does IPOPT choose?</legend>
  <label><input type="radio" name="mpc09-ball-opti-0" value="1"> Five accelerations</label>
  <label><input type="radio" name="mpc09-ball-opti-0" value="2"> Five independent target positions</label>
  <label><input type="radio" name="mpc09-ball-opti-0" value="3"> The sample period</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Solve the problem

CasADi builds symbolic expressions. `import casadi as ca` gives access to `ca.Opti()`, which holds the decision variables, objective and constraints. `variable(BALL_STEPS)` creates one free acceleration per sample. `bound` adds lower and upper inequalities to the expressions. IPOPT chooses values for the variables when `solve()` runs. `solution.value(acceleration)` retrieves the resulting numerical command vector. A failed Opti solve raises an exception. The comparison checks do-mpc’s solver status and checks both plans for bound violations.

```python
--8<-- "examples/09-numerical-optimization/ball-opti/solve_ball.py:solve"
```

`make_step(initial)` returns the first command from do-mpc. Enabling `store_full_solution` when constructing the controller also lets us read the whole first plan with `data.prediction(("_u", "acceleration"))`. The lab rolls both command sequences through the same equations before comparing costs.

```python
--8<-- "examples/09-numerical-optimization/ball-opti/solve_ball.py:reference"
```

<fieldset class="quiz" data-answer="2" data-explanation="Both plans are scored on exactly the five future states.">
  <legend>Which states contribute to the reported comparison cost?</legend>
  <label><input type="radio" name="mpc09-ball-opti-1" value="1"> The initial state alone</label>
  <label><input type="radio" name="mpc09-ball-opti-1" value="2"> The five future states</label>
  <label><input type="radio" name="mpc09-ball-opti-1" value="3"> Only the terminal state</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run and read the graph

From the repository root, install the optimization extra and run the lab.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/ball-opti/solve_ball.py --save outputs/module09-ball.svg
```

Expect both lines to overlap in the graph. The first command should be about +2 m/s². Both plans report a five-state cost of 461.9468. Read accelerations at the start of each interval and predicted states at its end.

![Ball optimization with CasADi results](images/ball.svg)

<fieldset class="quiz" data-answer="3" data-explanation="The solver enforces the interval on every command.">
  <legend>What does an acceleration bound constrain?</legend>
  <label><input type="radio" name="mpc09-ball-opti-2" value="1"> The step duration</label>
  <label><input type="radio" name="mpc09-ball-opti-2" value="2"> The number of solver iterations</label>
  <label><input type="radio" name="mpc09-ball-opti-2" value="3"> Each candidate command</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise

Predict the first acceleration after changing `SPEED_WEIGHT` to 100. Temporarily run only the Opti plan in `main` so the unchanged do-mpc weights do not invalidate the comparison.

??? success "Worked solution"
    Set `SPEED_WEIGHT = 100.0` in `models.py` and pass only `("Opti / IPOPT", solve_ball())` in the list given to `compare`. The first command falls below 2 m/s² because velocity now costs more throughout the horizon. Restore the original weight and matched comparison afterward.

---

[Prerequisite · Module 08](../08-mpc-library/index.md) · [Module 09 overview](index.md) · [Next topic](adaptive-cruise.md)
