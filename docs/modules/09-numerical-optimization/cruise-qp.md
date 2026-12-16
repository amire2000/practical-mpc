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

## Exercise · Compare IPOPT and OSQP

1. Run the command above with the original measurements. For each solver, record the first acceleration, reported bound violation and median decision time.
2. Predict whether the first command will brake harder or more gently if the car was already braking at −1.5 m/s². Open `examples/09-numerical-optimization/cruise-qp/compare_cruise_solvers.py` and change the fourth value in `measurements` from `-0.4` to `-1.5`. Run the same command again and record both rows. Each run gives both solvers the same measurements, horizon, cost and bounds.
3. Check whether the first commands agree and whether either solver reports a bound violation. For each snapshot, divide the IPOPT median by the OSQP median. A ratio above 1 means the OSQP solve call was faster in that run. Repeat the timing and see whether the ranking holds. Restore the original measurement when finished.

??? success "Worked solution"
    Both solvers give about −1.5711 m/s² for the original snapshot and −2.1900 m/s² for the modified snapshot, with zero reported bound violation in both cases. The first command shifts toward stronger braking because the cost penalizes changes from the previous command. The script also checks agreement across the full command sequence.

    Use your own median times for the ratio. The timing includes the CVXPY and CasADi interfaces and repeats one fixed decision per snapshot. It measures how those two solver setups perform in this exercise.

---

[Previous topic](ball-scipy.md) · [Next module · Tuning (planned)](../../syllabus.md#10-tuning)
