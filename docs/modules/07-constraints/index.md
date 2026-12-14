# Module 07 · Constraints

## By the end, you will be able to

- Use the action set to enforce **[acceleration bounds](#set-the-acceleration-bounds)**.
- Reject predictions that break a **[hard speed limit](#check-every-sample)** and choose the lowest-cost feasible plan.
- Report **[infeasibility](#recover-when-every-plan-is-rejected)** and apply one bounded recovery command.

[Prerequisite · PID versus MPC](../06-pid-versus-mpc/index.md)

---

## Set the acceleration bounds

Imagine rolling the ball toward a marker through an area with a speed limit. A plan could get closer to the marker by going faster, but the limit still applies. Start the ball at 0 m with a velocity of 1.6 m/s toward the marker at 10 m.

The **acceleration bounds** come from the available commands. The search still chooses between −2, 0 and +2 m/s² at each of five steps. With a 0.2 s sample time, even the strongest braking command can change the velocity by only 0.4 m/s in one step.

---

## Check every sample

Speed is the magnitude of velocity. A limit of 2 m/s allows velocities from −2 to +2 m/s. Check the measured state and each of the five predicted samples. The velocity changes linearly within a step because its acceleration stays constant, so two endpoints within the limit also bound the speed between them.

A **feasible** plan satisfies the limit throughout the prediction. The controller chooses the lowest-cost plan from that group. The speed penalty from Module 02 still affects the score. The hard limit determines whether the plan can be considered at all.

??? example "Python source for the speed check"
    ```python
    --8<-- "examples/07-constraints/speed-limit/constrain_speed.py:constraint"
    ```

<fieldset class="quiz" data-answer="reject" data-explanation="Speed is the magnitude of velocity. A velocity of −2.4 m/s has a speed of 2.4 m/s, so this sample violates the limit.">
  <legend>A candidate reaches −2.4 m/s midway through its prediction and ends at rest. What happens with a 2 m/s limit?</legend>
  <label><input type="radio" name="mpc-07-limit" value="keep-final"> Keep it because its final speed is zero.</label>
  <label><input type="radio" name="mpc-07-limit" value="reject"> Reject it because it exceeds the speed limit along the way.</label>
  <label><input type="radio" name="mpc-07-limit" value="keep-reverse"> Keep it because the violation occurs while moving backward.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run the constrained search

From the course directory, run the lab. Omit `--save` to open the plots on a desktop.

```bash
uv run --locked python examples/07-constraints/speed-limit/constrain_speed.py --save outputs/speed-constraint.png
```

```text
Target: 10 m | Initial velocity: 1.6 m/s | Speed limit: 2 m/s
Allowed accelerations (m/s²): (-2.0, 0.0, 2.0)
Feasible: 171 | Rejected: 72
Peak speed of cheapest plan before filtering: 3.20 m/s
Lowest-cost feasible plan (m/s²): (2.0, 0.0, 0.0, 0.0, -2.0) | Cost: 402.2528
Applied: +2 m/s² | Next position: 0.36 m | Next velocity: 2.00 m/s
Saved outputs/speed-constraint.png
```

![Dashed rejected paths exceed the 2 m/s limit. The highlighted feasible plan reaches 2 m/s after 0.2 s, coasts at the limit for three samples, and then brakes. A second panel shows the corresponding position paths.](images/speed-constraint.png)

The cheapest plan before filtering would reach 3.20 m/s. The chosen plan can accelerate for one sample because it reaches exactly 2.00 m/s. A second +2 m/s² command would take it to 2.40 m/s, so the chosen plan coasts next. The lab applies just the first command, as in Module 05.

<fieldset class="quiz" data-answer="feasible" data-explanation="The speed limit defines which plans may be considered. The cost ranks the plans that remain.">
  <legend>Which plan should the search select?</legend>
  <label><input type="radio" name="mpc-07-cost" value="all"> The cheapest plan across all 243 candidates.</label>
  <label><input type="radio" name="mpc-07-cost" value="slowest"> The plan with the lowest peak speed.</label>
  <label><input type="radio" name="mpc-07-cost" value="feasible"> The cheapest plan that satisfies the speed limit at every sample.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Recover when every plan is rejected

Lower the speed limit to 1 m/s. The ball already exceeds that limit, and even full braking leaves it moving at 1.2 m/s after the first sample. The search is **infeasible**, so the lab reports that every plan was rejected. It picks the allowed command that gives the smallest absolute velocity at the next sample and marks that one step as recovery.

```bash
uv run --locked python examples/07-constraints/speed-limit/constrain_speed.py --speed-limit 1 --save outputs/no-feasible-plan.png
```

![At a 1 m/s limit every candidate is rejected. A dark line marks the single recovery step, which reduces the speed from 1.6 m/s to 1.2 m/s and still ends above the limit.](images/no-feasible-plan.png)

With the ball moving forward, the recovery command is −2 m/s². The ball advances to 0.28 m while it slows. A receding-horizon loop would measure again and repeat the search from the new state.

??? example "Python source for choosing a command"
    ```python
    --8<-- "examples/07-constraints/speed-limit/constrain_speed.py:choice"
    ```

<fieldset class="quiz" data-answer="recover" data-explanation="Braking changes velocity by at most 0.4 m/s in one sample. Recovery reduces the speed to 1.2 m/s, which is still above the 1 m/s limit.">
  <legend>What does the recovery command accomplish in the 1 m/s run?</legend>
  <label><input type="radio" name="mpc-07-recovery" value="instant"> It brings the ball within the limit immediately.</label>
  <label><input type="radio" name="mpc-07-recovery" value="recover"> It reduces the speed while keeping acceleration within the allowed bounds.</label>
  <label><input type="radio" name="mpc-07-recovery" value="hold"> It keeps the speed unchanged until a feasible plan appears.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Give the search more room

Rerun the lab with `--speed-limit 4`. Predict how many plans are rejected and whether the winning plan still needs to coast at 2 m/s. Compare it with the default run.

??? success "Numerical check"
    All 243 plans are feasible. Even five consecutive +2 m/s² commands peak at 3.60 m/s. The lowest-cost plan peaks at 3.20 m/s, so it can accelerate past 2.00 m/s.

[Next in the syllabus · Numerical optimization](../../syllabus.md#08-numerical-optimization)
