# Module 06 · PID versus MPC

## By the end, you will be able to

- Design a **[fair comparison](#set-up-a-fair-test)** that gives both controllers the same ball, target and acceleration bounds.
- Explain how **[PID feedback](#compare-how-the-controllers-pick-an-action)** and MPC choose the next acceleration.
- Compare **[overshoot](#measure-the-results)**, **[settling time](#measure-the-results)**, final position error and decision time.

[Prerequisite · Receding horizon](../05-receding-horizon/index.md)

---

## Set up a fair test

You want to park the ball at a marker 10 m away. Both controllers start with the ball at 0 m and at rest. Each reads position and velocity every 0.2 s and holds its command until the next sample. Both can accelerate or brake at up to 2 m/s². Run each for 50 decisions, or 10 seconds.

The controllers have the same acceleration bounds. PID can choose any value within those bounds. The brute-force MPC from Module 05 chooses among −2, 0 and +2 m/s². Record that difference when comparing the results because smaller commands can help make fine corrections near the marker.

<fieldset class="quiz" data-answer="same-setup" data-explanation="A shared plant, starting state, sample period and acceleration bounds let you compare the controller choices in the same scenario.">
  <legend>Which setup gives a fair comparison?</legend>
  <label><input type="radio" name="mpc-06-setup" value="same-setup"> Give both controllers the same plant, starting state, sample period and acceleration bounds.</label>
  <label><input type="radio" name="mpc-06-setup" value="unequal-limits"> Allow larger acceleration for the controller that reacts more slowly.</label>
  <label><input type="radio" name="mpc-06-setup" value="different-starts"> Start each controller from the position where it performs best.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Compare how the controllers pick an action

The **PID** controller asks how far the ball is from the marker, how much error has accumulated, and how quickly the error is changing. The proportional term pulls the ball toward the marker. The integral term adds a correction for persistent error. With a fixed target, the error decreases at exactly the rate the ball moves toward it, so the derivative term uses negative measured velocity to damp the motion.

The gains are 1.5, 0.01 and 2.4 for the proportional, integral and derivative terms. Keep the integral small in this experiment so the ball can settle within the ten-second test. If the requested acceleration hits a limit, freeze the integral whenever the current error would push the command farther beyond that limit. This is **anti-windup**.

**MPC** predicts each of the 243 five-command plans, scores the future samples and selects the first command from the lowest-cost plan.

??? example "Python source for the two controller decisions"
    ```python
    --8<-- "examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py:controllers"
    ```

<fieldset class="quiz" data-answer="slow-down" data-explanation="When the ball moves towards the marker, the position error decreases. The negative velocity term reduces the acceleration that the proportional term requests.">
  <legend>What does the PID derivative term do when the ball is moving quickly toward the marker?</legend>
  <label><input type="radio" name="mpc-06-derivative" value="increase"> It increases acceleration toward the marker.</label>
  <label><input type="radio" name="mpc-06-derivative" value="slow-down"> It reduces the requested acceleration toward the marker.</label>
  <label><input type="radio" name="mpc-06-derivative" value="unused"> It stays at zero while the target is fixed.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Measure the results

- **Overshoot** is the largest sampled distance beyond the marker. Report zero if the ball never goes past it.
- **Final position error** is the absolute distance from the marker at 10 s.
- **Settling time** is the first sample from which the ball stays within 0.10 m of the marker and its speed stays at or below 0.10 m/s for the rest of the run.
- **Decision time** is the median duration of one controller call. It excludes simulation and plotting. Compare the timings on the same machine and expect them to vary between runs.

??? example "Python source for the shared trial and settling check"
    ```python
    --8<-- "examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py:benchmark"
    ```

Run the benchmark from the course directory. Omit `--save` to open the plots in Matplotlib.

```bash
uv run python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --save outputs/controller-benchmark.png
```

```text
Target 10 m | step 0.2 s | 50 decisions | push +0 m/s
PID gains: kp=1.5, ki=0.01, kd=2.4 | MPC actions: (-2.0, 0.0, 2.0)
Settling bands: ±0.10 m and ±0.10 m/s
Controller    Overshoot (m)  Final error (m)     Settle (s)   Median (µs)
PID                   0.056            0.056           6.40           0.4
MPC                   0.000            0.080           5.60         418.2
Saved outputs/controller-benchmark.png
```

![Position, velocity and acceleration for PID and MPC. MPC approaches the 10 m marker from below. PID passes it slightly. Both controllers stay within the same acceleration bounds.](images/controller-benchmark.png)

In this run, MPC settles 0.80 s sooner and avoids overshoot. PID finishes slightly closer to the marker and takes less time per decision. The plots show the continuous choices made by PID and the three distinct acceleration levels used by MPC.

<fieldset class="quiz" data-answer="keep-watching" data-explanation="The ball must remain inside both the position and speed bands. Crossing the marker at speed can immediately carry it out of the position band again.">
  <legend>The ball crosses the marker at 0.4 m/s. Has it settled at that sample?</legend>
  <label><input type="radio" name="mpc-06-settle" value="yes"> Yes. Its position error is zero.</label>
  <label><input type="radio" name="mpc-06-settle" value="keep-watching"> No. Its speed is outside the settling band.</label>
  <label><input type="radio" name="mpc-06-settle" value="accelerating"> It depends only on whether its acceleration is zero.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Give each controller the same push

Add 2 m/s to the ball's velocity at 1.6 s in both runs. Keep the gains, cost, target and acceleration bounds fixed. Before running the benchmark, predict how each controller will respond. Compare their final errors and check whether each stays in both settling bands.

```bash
uv run python examples/06-pid-versus-mpc/ball-benchmark/compare_controllers.py --push 2 --save outputs/controller-benchmark-push.png
```

??? success "Numerical check"
    PID overshoots by about 0.053 m and settles at 5.40 s. MPC stays below the marker and stops at 9.88 m, leaving a 0.12 m error. It stays outside the 0.10 m position band at the end of this run.

[Next in the syllabus · Constraints](../../syllabus.md#07-constraints)
