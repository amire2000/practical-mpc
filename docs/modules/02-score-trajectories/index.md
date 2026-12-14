# Module 02 · Score trajectories

## By the end, you will be able to

- Use **[squared position error](#score-one-sample)** to measure how far the ball is from the marker.
- Adjust the **[speed weight](#change-the-speed-weight)** to trade off staying close to the marker and slowing down.
- Add the future sample costs into a **[trajectory score](#score-all-five-samples)** and compare candidate commands.

[Prerequisite · Predict movement](../01-predict-movement/index.md)

---

## Would you rather pass the marker or stop short?

The ball starts at 0 m and 2 m/s, as in Module 01. Move the marker to **1.5 m**. After one second of braking, the ball stops at **1 m**. If it coasts, its acceleration is zero, so it keeps moving at **2 m/s**. It passes the marker and is at **2 m** when the one-second prediction ends. If we simulate another second of coasting, it reaches **4 m**. At the one-second mark, both predictions put the ball half a metre from the marker. Which outcome would you prefer if you were trying to park?

Give each outcome a cost. A lower cost means the predicted motion better matches what you asked the controller to do.

---

## Score one sample

**Position cost** measures how far the ball is from the marker. Subtract the predicted position from the marker position and square the difference. Errors of the same size on either side of the marker give the same position cost.

```text
position cost = (marker position − predicted position)²
```

**Sample cost** adds the cost of moving at that sample. The desired velocity is zero, so multiply the squared predicted velocity by the speed weight.

```text
sample cost = position cost + speed weight × predicted velocity²
```

At **1.0 s**, substitute the marker position **1.5 m**, the speed weight **0.5**, and each candidate's predicted position and velocity.

- **Brake · 1 m, 0 m/s**<br>
  Position cost = `(1.5 − 1)² = (+0.5)² = 0.25`<br>
  Sample cost = `(1.5 − 1)² + 0.5 × 0² = 0.25 + 0 = 0.25`
- **Coast · 2 m, 2 m/s**<br>
  Position cost = `(1.5 − 2)² = (−0.5)² = 0.25`<br>
  Sample cost = `(1.5 − 2)² + 0.5 × 2² = 0.25 + 2.00 = 2.25`
- **Accelerate · 3 m, 4 m/s**<br>
  Position cost = `(1.5 − 3)² = (−1.5)² = 2.25`<br>
  Sample cost = `(1.5 − 3)² + 0.5 × 4² = 2.25 + 8.00 = 10.25`

Braking and coasting each contribute **0.25** from position error. Coasting adds **2.00** for speed, giving it the higher full cost at this sample.

<fieldset class="quiz" data-answer="same" data-explanation="Squaring the errors of +0.5 m and −0.5 m gives 0.25 in both cases.">
  <legend>How do the position costs compare at 1 m and 2 m with a marker at 1.5 m?</legend>
  <label><input type="radio" name="mpc-02-position" value="short"> The position cost is smaller at 1 m.</label>
  <label><input type="radio" name="mpc-02-position" value="same"> The position costs are equal.</label>
  <label><input type="radio" name="mpc-02-position" value="past"> The position cost is smaller at 2 m.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Score all five samples

Score each prediction at 0.2, 0.4, 0.6, 0.8 and 1.0 s and then add the five costs. Each command now gets credit for what it does along the way. Coasting gets closer to the marker earlier than braking, which is why its position-only sum is lower even though the endpoint position errors have the same magnitude. The initial state at time zero is the same for every command, so start the sum at the first predicted sample.

??? example "Python source for the trajectory score"
    ```python
    --8<-- "examples/02-score-trajectories/ball-cost/score_trajectories.py:cost"
    ```

<fieldset class="quiz" data-answer="five" data-explanation="The score is the sum at 0.2 through 1.0 s. Time zero is the initial state shared by every candidate.">
  <legend>Which samples contribute to the trajectory score?</legend>
  <label><input type="radio" name="mpc-02-samples" value="last"> Only the state at 1.0 s.</label>
  <label><input type="radio" name="mpc-02-samples" value="six"> All six plotted states, including time zero.</label>
  <label><input type="radio" name="mpc-02-samples" value="five"> All five states after time zero.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Change the speed weight

Run the full example from the course directory. The printed table and stacked bars show how much of each score comes from position error and how much comes from speed.

```bash
uv run python examples/02-score-trajectories/ball-cost/score_trajectories.py --save outputs/trajectory-scores.png
```

Omit `--save` to open a Matplotlib window on a desktop.

```text
Marker: 1.5 m   Speed weight: 0.5
Command      Position cost   Speed cost     Total
Brake               3.0164       2.4000    5.4164
Coast               2.0500      10.0000   12.0500
Accelerate          4.2164      26.4000   30.6164
Lowest cost: Brake
Saved outputs/trajectory-scores.png
```

![Position traces and stacked cost bars. Braking stops below the marker and scores 5.42, coasting passes the marker and scores 12.05, and accelerating scores 30.62.](images/trajectory-scores.png)

Rerun with the speed weight set to zero. Coasting now has the lowest score at **2.0500**, ahead of braking at **3.0164**. With the default weight of 0.5, braking wins because coasting's time spent at 2 m/s is costly.

```bash
uv run python examples/02-score-trajectories/ball-cost/score_trajectories.py --speed-weight 0 --save outputs/trajectory-position-only.png
```

<fieldset class="quiz" data-answer="scores" data-explanation="The weight belongs to the cost calculation. The initial state and acceleration commands still generate the same paths.">
  <legend>What changes when you change only the speed weight?</legend>
  <label><input type="radio" name="mpc-02-weight" value="paths"> The ball's predicted stopping distance.</label>
  <label><input type="radio" name="mpc-02-weight" value="scores"> The scores and possibly the ranking.</label>
  <label><input type="radio" name="mpc-02-weight" value="marker"> The marker and the position costs.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Find where the ranking changes

Predict which command will win at weights **0.05** and **0.10**. Run the example with each weight and compare the totals for braking and coasting. Explain why the coasting score increases faster even though both commands use the same weight.

??? success "Numerical check"
    At 0.05, coasting wins with 3.0500 versus 3.2564 for braking. At 0.10, braking wins with 3.4964 versus 4.0500 for coasting. The unweighted sum of squared speeds is 20 for coasting and 4.8 for braking, so coasting adds more cost for each increase in weight.

[Next · Prediction horizon](../03-prediction-horizon/index.md)
