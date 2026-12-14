# Module 05 · Receding horizon

## By the end, you will be able to

- Implement **[receding-horizon control](#apply-one-command-then-replan)** by applying one command before solving again.
- Compare a **[previous forecast and a revised forecast](#compare-the-forecasts)** after a push changes the ball's velocity.

[Prerequisite · Brute-force MPC](../04-brute-force-mpc/index.md)

---

## Apply one command, then replan

When parking, you can plan to accelerate and then brake. If a slope makes the car move faster than expected, you can brake earlier. The ball controller gets the same opportunity every 0.2 s.

```mermaid
flowchart LR
    M[Measure position and velocity] --> P[Evaluate five-command plans]
    P --> A[Apply the first command for one sample]
    A --> M
```

The prediction window stays five steps long and moves forward with each measurement. The run lasts 50 decisions, or 10 seconds, while each decision still looks just one second ahead.

??? example "Python source for the feedback loop"
    ```python
    --8<-- "examples/05-receding-horizon/push-recovery/replan_after_push.py:replan"
    ```

<fieldset class="quiz" data-answer="0" data-explanation="The five commands tell the controller what could happen over the next second. It applies only the first command for 0.2 s, then measures the ball's position and velocity and computes a fresh five-command plan. The other four commands helped score the old plan. At 1.6 s, the push makes the ball faster than expected, so replanning changes the next command from accelerating to braking.">
  <legend>How many commands do you apply before finding a new plan?</legend>
  <label><input type="radio" name="mpc-05-1" value="0"> One</label>
  <label><input type="radio" name="mpc-05-1" value="1"> Five</label>
  <label><input type="radio" name="mpc-05-1" value="2"> Fifty</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Compare the forecasts

The ball starts from rest at 0 m with a marker at 10 m. At 1.6 s, a brief push adds 2 m/s to its velocity before the controller reads the state. The ball's position is continuous across the push. The search sees the higher velocity and starts braking.

```bash
uv run python examples/05-receding-horizon/push-recovery/replan_after_push.py --save outputs/replanning.png
```

Omit `--save` to animate the executed path and the current forecast in a Matplotlib window on a desktop.

```text
Push at 1.6 s: +2 m/s
Expected velocity: 3.20 m/s   Measured velocity: 5.20 m/s
Next command before the push: +2 m/s²
Revised command after the push: -2 m/s²
Final state at 10 s: p=9.88 m   v=0.00 m/s
Distance from marker: 0.12 m
Saved outputs/replanning.png
```

![The executed path stops at 9.88 m. Velocity forecasts on a shared time axis diverge at 1.6 s, where the previous plan expected 3.2 m/s and the new plan starts from 5.2 m/s before braking.](images/replanning.png)

The previous forecast starts at 1.4 s. Its first future sample predicts the velocity at 1.6 s, and its second command is what it planned to apply then. The revised forecast starts at the measured state at 1.6 s, so its first command is the one actually applied.

<fieldset class="quiz" data-answer="1" data-explanation="The push raises the measured velocity from the old forecast of 3.20 m/s to 5.20 m/s.">
  <legend>What tells the controller the previous forecast needs revising?</legend>
  <label><input type="radio" name="mpc-05-2" value="0"> The marker moves.</label>
  <label><input type="radio" name="mpc-05-2" value="1"> The velocity measurement is higher than predicted.</label>
  <label><input type="radio" name="mpc-05-2" value="2"> The sample time decreases.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Run without a push

Predict whether the controller will still brake at 1.6 s. Rerun with a zero velocity jump and compare the revised command and final position.

```bash
uv run python examples/05-receding-horizon/push-recovery/replan_after_push.py --push 0 --save outputs/replanning-no-push.png
```

<fieldset class="quiz" data-answer="2" data-explanation="Receding-horizon control repeats the optimization after each sample, even when the model predicted the state accurately.">
  <legend>With the push removed, what causes a new search at 1.6 s?</legend>
  <label><input type="radio" name="mpc-05-3" value="0"> Only a mismatch would trigger a search.</label>
  <label><input type="radio" name="mpc-05-3" value="1"> The controller first waits for all five commands.</label>
  <label><input type="radio" name="mpc-05-3" value="2"> Every new measurement starts another search.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

??? success "Numerical check"
    With no push, the measured velocity at 1.6 s is 3.20 m/s, which matches the previous forecast. The new first command is +2 m/s². At 10 s the ball is at 9.92 m and at rest. The finite horizon and discrete accelerations can leave residual position error.

[Next · PID versus MPC](../06-pid-versus-mpc/index.md)
