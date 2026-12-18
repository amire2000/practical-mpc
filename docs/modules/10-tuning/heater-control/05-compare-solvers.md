# Stage 5 · Compare solver combinations

By the end, you will be able to

- Explain why the heater can be written as a [**quadratic program**](#1-write-the-same-problem-for-both-solvers).
- Run a [**matched solver comparison**](#2-compare-three-starting-conditions) and check the solutions before interpreting timing.

All three combinations answer the same question: what heater power should we apply first? For this exercise, return to the Stage 2 metal block. Keep the heat balance and objective fixed. CasADi with two backends lets you compare solvers. OSQP through two libraries lets you compare how the model is expressed and passed to the same solver family.

---

## 1. Write the same problem for both solvers

The temperature update is linear in temperature and heater power, and the bounds on power are linear. The objective adds squared temperature errors and squared changes in power. Together these form a **convex quadratic program**, which OSQP can solve. IPOPT can solve this problem too and can also handle smooth nonlinear models.

```python
--8<-- "examples/10-tuning/heater-control/compare_solvers.py:problem"
```

### Build the variables and constraints once

| CasADi declaration | What it holds |
| --- | --- |
| `power = problem.variable(HORIZON)` | 30 power settings the solver can choose, one per second. |
| `temperature = problem.variable(HORIZON + 1)` | 31 temperatures, including the current sample and the prediction after each command. |
| `start = problem.parameter()` | The measured starting temperature supplied before a solve. |
| `previous_power = problem.parameter()` | The last applied power, used to compute the penalty on the first change in power. |

The equality `temperature[0] == start` fixes the first temperature. The heat-balance equality links each later temperature to the preceding temperature and power. The bounds restrict every planned power setting to 0–40 W. Finally, `problem.minimize(cost)` gives both solvers the same temperature-tracking and power-change terms.

### CasADi with IPOPT

Create the problem with `ca.Opti()`. After adding the variables, constraints, and objective, call `problem.solver("ipopt", {"print_time": False}, {"print_level": 0})`. The second argument sets CasADi options. The third sets IPOPT options. These settings reduce console output. CasADi supplies the derivatives of the objective and constraints that IPOPT uses during its solve.

### CasADi with OSQP

Create the problem with `ca.Opti("conic")`, then add the same variables, constraints, and objective. Call `problem.solver("osqp", options)` with an `"osqp"` dictionary inside `options`, as shown above. CasADi converts the quadratic objective and linear constraints to the form OSQP expects. The example sets `eps_abs` and `eps_rel` to set the solver's stopping tolerances, and `max_iter` to limit iterations. The tolerances guide when OSQP stops. The benchmark checks the returned constraints separately.

### Set values and initialize each solve

For the approaching-target snapshot, the block is at **31 °C** and the previous command was **30 W**. Both solver instances receive the same values and initial guesses:

```python
problem.set_value(start, 31.0)
problem.set_value(previous_power, 30.0)

problem.set_initial(power, 30.0)
problem.set_initial(temperature, 31.0)

solution = problem.solve()
first_power = solution.value(power)[0]
```

- **Set values.** `set_value` supplies known data. The starting temperature is fixed by the initial-state equality. The previous power is fixed for calculating the first move's cost.
- **Set initial guesses.** A scalar passed to `set_initial` fills every entry of that variable. Here the guess is 30 W across the horizon and 31 °C at every sample. The guess can violate the heat-balance equations. The solver adjusts the trajectory to satisfy them.
- **Solve and read the answer.** `solution.value(power)` returns all 30 planned powers. Both solvers choose about **28.713 W** first for this snapshot. In a feedback loop, you would apply that first value and then update the parameters for the next solve.

### CVXPY with OSQP

Declare the same decision variables with `cp.Variable` and the known values with `cp.Parameter`. Build the objective with `cp.sum_squares` and pass the heat balance and bounds as a list of constraints. CVXPY checks that the formulation follows its convex modeling rules and converts it to a form OSQP can solve.

```python
--8<-- "examples/10-tuning/heater-control/compare_solvers.py:cvxpy"
```

Set the two parameter values before calling `solve(solver=cp.OSQP, ...)`. This benchmark passes `warm_start=False` on the CVXPY path to avoid reusing the previous solution or cached solver workspace. It does not pass the CasADi initial guesses through CVXPY.

```python
--8<-- "examples/10-tuning/heater-control/compare_solvers.py:cvxpy-solve"
```

After checking that `problem.status` is `cp.OPTIMAL`, read the planned sequence from `power.value` and take `power.value[0]` for the first command.

---

## 2. Compare three starting conditions

Each snapshot is a single 30-second plan at one-second intervals. All three combinations receive identical inputs for each snapshot.

| Snapshot | Current temperature | Previous power | First command from all three |
| --- | ---: | ---: | ---: |
| Cold start | 20 °C | 0 W | 28.743 W |
| Approaching target | 31 °C | 30 W | 28.713 W |
| At target | 32 °C | 12 W | 12.000 W |

At the target, 12 W offsets the steady heat loss. Holding that command yields practically zero tracking and power-change cost.

```sh
.venv/bin/python examples/10-tuning/heater-control/compare_solvers.py --save outputs/module10-solvers.svg
```

![Predictions from all three combinations overlap for all three snapshots. The upper row shows temperature and the lower row shows planned power.](images/solver-comparison.svg)

---

## 3. Check agreement before comparing speed

1. **Check feasibility.** The benchmark measures the largest violation of the temperature update, initial temperature, and power bounds. It requires a numerical residual below $10^{-4}$ when evaluated in each constraint's own units.
2. **Compare first commands and costs.** The cold-start cost is about 1759.29 for all three. Agreement gives a basis for comparing speed.
3. **Compare timing.** The script excludes setup, one untimed solve, and plotting. It reports the median wall-clock duration of seven `solve()` calls per solver and snapshot. In one cold-start run, the medians were about 5.78 ms for CasADi + IPOPT, 0.51 ms for CasADi + OSQP, and 1.46 ms for CVXPY + OSQP. These are end-to-end Python call times, including interface overhead and any solver preparation during the call. The interfaces can assemble different internal problem representations, and this example does not impose identical initialization on them.

---

## Summary · When to choose each combination

| Combination | Advantages | Trade-offs |
| --- | --- | --- |
| **CasADi + IPOPT** | Expresses smooth nonlinear models and constraints. CasADi supplies derivatives for IPOPT. | Uses a general nonlinear solver even for a simple QP. For nonconvex problems, the result can depend on the starting guess. |
| **CasADi + OSQP** | Keeps the CasADi model and uses a solver specialized for convex QPs. Fits the linear heater model with its quadratic cost. | The problem must fit OSQP's QP form. Moving to nonlinear dynamics such as the planar drone requires a different solver or a reformulation. |
| **CVXPY + OSQP** | Makes the convex objective and constraints easy to read and checks their convex structure. Parameters make it easy to reuse the heater problem for new measurements. | Conversion and the Python interface can add overhead. Expressions must follow CVXPY's convex modeling rules, and OSQP still requires a convex QP. |

For the heater, either OSQP interface fits. Choose CVXPY for a direct convex formulation, or keep CasADi if you want the example to share the modeling interface used in the nonlinear labs.

---

## Exercise

At the 32 °C snapshot, change the previous power from 12 W to 0 W. Predict what happens to the first command and whether both solvers still agree.

??? success "Worked solution"
    The first power drops below 12 W because jumping from zero to 12 W incurs a power-change cost. The model can tolerate a small temperature drop while power ramps up. All three combinations should still agree because they receive the same changed problem.

---

## Checkpoints

<div class="quiz" data-answer="0" data-explanation="The form of the equations and objective determines solver compatibility.">
  <fieldset>
    <legend>Why can OSQP solve this heater problem?</legend>
    <p><a href="#1-write-the-same-problem-for-both-solvers">Review the explanation</a></p>
    <label><input type="radio" name="05-question-1" value="0"> It has linear constraints and a convex quadratic cost.</label>
    <label><input type="radio" name="05-question-1" value="1"> There is only one temperature state.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="1" data-explanation="Both solvers must evaluate the same first command change.">
  <fieldset>
    <legend>Why match previous heater power?</legend>
    <p><a href="#2-compare-three-starting-conditions">Review the explanation</a></p>
    <label><input type="radio" name="05-question-2" value="0"> It sets the outdoor temperature.</label>
    <label><input type="radio" name="05-question-2" value="1"> It affects the penalty on the first power change.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="0" data-explanation="Timing is meaningful when both results solve the same problem to comparable accuracy.">
  <fieldset>
    <legend>What should you check before comparing solve time?</legend>
    <p><a href="#3-check-agreement-before-comparing-speed">Review the explanation</a></p>
    <label><input type="radio" name="05-question-3" value="0"> Feasibility and agreement on cost and command.</label>
    <label><input type="radio" name="05-question-3" value="1"> Only whether the graph has two lines.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

[Previous · Door disturbance](04-door-disturbance.md) · [Heater control overview](index.md)
