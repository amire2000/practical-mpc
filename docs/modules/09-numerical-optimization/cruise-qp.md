# Cruise solver comparison with CVXPY and OSQP

By the end, you will be able to

- Recognize the cruise controller as a **[quadratic program](#prediction-and-objective)**.
- Compare **[OSQP and IPOPT](#solve-the-problem)** on matched inputs and limits.

This optional lab freezes one cruise decision at a 20 m gap, 15 m/s ego speed, 12 m/s lead speed and previous acceleration of −0.4 m/s². Both solvers use 12 samples of 0.25 s, acceleration bounds of −4 to +2 m/s² and a command-change weight of 12.

---

## Prediction and objective

With fixed measurements, every predicted gap and speed is a constant plus a weighted sum of commands. Such expressions are affine. Their squared errors give a convex quadratic objective. For example, with zero first acceleration, the first gap is `20 + 0.25 * (12 - 15) = 19.25` m. The first desired gap is 23 m, giving a squared error contribution of `(-3.75)**2 = 14.0625`.

<fieldset class="quiz" data-answer="1" data-explanation="The motion updates are affine and the objective sums squares.">
  <legend>Why can OSQP solve this cruise problem?</legend>
  <label><input type="radio" name="mpc09-cruise-qp-0" value="1"> It has a convex quadratic objective and affine constraints</label>
  <label><input type="radio" name="mpc09-cruise-qp-0" value="2"> It has integer commands</label>
  <label><input type="radio" name="mpc09-cruise-qp-0" value="3"> The simulator predicts nonlinear tire forces</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Solve the problem

Use `import cvxpy as cp` to express the objective with `cp.square` and the constraints with comparisons. `cp.Problem` combines them and `problem.solve(solver=cp.OSQP)` selects a solver designed for convex quadratic programs. Read `acceleration.value` when `problem.status` is optimal. Check status when changing a constraint or tightening tolerances. The timer covers ten front-end solve calls after an untimed call, including solver-interface overhead. It measures one repeated decision on your machine.

```python
--8<-- "examples/09-numerical-optimization/cruise-qp/compare_cruise_solvers.py:solve"
```

<fieldset class="quiz" data-answer="2" data-explanation="Matching the data and model isolates differences between the solvers.">
  <legend>Why do both solvers receive the same measurements?</legend>
  <label><input type="radio" name="mpc09-cruise-qp-1" value="1"> To guarantee identical runtime</label>
  <label><input type="radio" name="mpc09-cruise-qp-1" value="2"> To compare the same decision</label>
  <label><input type="radio" name="mpc09-cruise-qp-1" value="3"> To disable constraints</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run and read the graph

From the repository root, install the optimization extra and run the lab.

```bash
uv sync --extra optimization
.venv/bin/python examples/09-numerical-optimization/cruise-qp/compare_cruise_solvers.py --save outputs/module09-qp.svg
```

The graph should show overlapping predicted gaps and commands. Both solvers chose −1.5711 m/s² first, with zero reported bound violation. The script also prints median decision time for each solver. Timing depends on your machine and library versions.

![Cruise solver comparison with CVXPY and OSQP results](images/qp.svg)

<fieldset class="quiz" data-answer="3" data-explanation="The timer wraps the repeated solve calls on one snapshot.">
  <legend>What does the reported median measure?</legend>
  <label><input type="radio" name="mpc09-cruise-qp-2" value="1"> Vehicle braking time</label>
  <label><input type="radio" name="mpc09-cruise-qp-2" value="2"> Full program startup time</label>
  <label><input type="radio" name="mpc09-cruise-qp-2" value="3"> Elapsed time for front-end solve calls after warm-up</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise

Change the previous acceleration from −0.4 to −1.5 m/s². Predict which part of the plan will respond first.

??? success "Worked solution"
    Change the fourth item of `measurements` to `-1.5`. The first command shifts toward stronger braking because the first change penalty references that previous acceleration. The two solver plans should still agree within tolerance.

---

[Previous topic](ball-scipy.md) · [Next module · Tuning (planned)](../../syllabus.md#10-tuning)
