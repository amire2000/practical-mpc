# Module 03 · Prediction horizon

## By the end, you will be able to

- Compute the **[prediction horizon](#choose-how-far-ahead-to-look)** from the sample time and step count.
- Compare three horizons while keeping the initial state and command fixed.

[Prerequisite · Score trajectories](../02-score-trajectories/index.md)

---

## Choose how far ahead to look

Imagine the ball is rolling at 2 m/s toward a marker 6 m away. If you look just one second ahead, the ball still seems far from the marker. Look four seconds ahead and the same ball has already passed it. The prediction did not change for the first second. You simply kept simulating for longer.

The **sample time** is the duration of one step. The **prediction horizon** is the window covered by all the future steps.

```text
prediction time = step count × sample time
```

At 0.2 s per sample, 5 steps give 1 s, 10 give 2 s, and 20 give 4 s. Every plot includes the initial state at time zero, so the five-step prediction has six plotted points.

<fieldset class="quiz" data-answer="1" data-explanation="Ten samples of 0.2 s cover 2 s.">
  <legend>How far ahead do 10 steps of 0.2 seconds predict?</legend>
  <label><input type="radio" name="mpc-03-1" value="0"> 0.2 s</label>
  <label><input type="radio" name="mpc-03-1" value="1"> 2 s</label>
  <label><input type="radio" name="mpc-03-1" value="2"> 10 s</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Compare predictions on shared axes

Run the lab from the course directory. All three panels start at 0 m and 2 m/s and apply zero acceleration. Common axis limits let you compare the actual duration and distance of each prediction.

```bash
uv run python examples/03-prediction-horizon/horizon-comparison/compare_horizons.py --save outputs/horizons.png
```

??? example "Python source for the horizon comparison"
    ```python
    --8<-- "examples/03-prediction-horizon/horizon-comparison/compare_horizons.py:horizons"
    ```

```text
Sample time: 0.2 s   Marker: 6 m
 5 samples | horizon 1 s | final position 2 m
10 samples | horizon 2 s | final position 4 m
20 samples | horizon 4 s | final position 8 m
Saved outputs/horizons.png
```

![Three plots with shared axes. The one-, two-, and four-second coasting predictions reach 2, 4, and 8 m. Only the longest prediction reaches the marker at 6 m.](images/horizons.png)

A longer horizon can reveal an event that a shorter one never reaches. Module 02 sums cost across the samples, so use the same horizon and sample time when comparing total costs across candidates.

<fieldset class="quiz" data-answer="2" data-explanation="At 2 m/s the ball needs 3 s to reach 6 m, so only the longest horizon includes it.">
  <legend>Why does the four-second prediction show the ball crossing the marker?</legend>
  <label><input type="radio" name="mpc-03-2" value="0"> It uses a faster ball.</label>
  <label><input type="radio" name="mpc-03-2" value="1"> It starts closer to the marker.</label>
  <label><input type="radio" name="mpc-03-2" value="2"> It includes the crossing at 3 s.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Sample twice as often

Set `SAMPLE_TIME = 0.1` in the lab and rerun it with the same step counts. Predict the new endpoints. How many steps give the original four-second horizon at that faster sampling rate?

<fieldset class="quiz" data-answer="0" data-explanation="The step count is fixed, so multiplying it by half the sample time halves the horizon.">
  <legend>What happens to the horizon if you halve the sample time and keep the step count?</legend>
  <label><input type="radio" name="mpc-03-3" value="0"> It halves.</label>
  <label><input type="radio" name="mpc-03-3" value="1"> It doubles.</label>
  <label><input type="radio" name="mpc-03-3" value="2"> It stays the same.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

??? success "Numerical check"
    The 5-, 10- and 20-step predictions now cover 0.5, 1 and 2 s and end at 1, 2 and 4 m. It takes 40 steps to look four seconds ahead at 0.1 s per sample.

[Next · Brute-force MPC](../04-brute-force-mpc/index.md)
