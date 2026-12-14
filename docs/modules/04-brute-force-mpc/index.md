# Module 04 · Brute-force MPC

## By the end, you will be able to

- Enumerate a set of **[command sequences](#build-the-candidate-plans)** across a fixed horizon.
- Use **[brute-force search](#score-and-select-a-plan)** to choose the least costly prediction and read its first command.

[Prerequisite · Prediction horizon](../03-prediction-horizon/index.md)

---

## Build the candidate plans

The ball starts at rest at 0 m, with a marker at 10 m. In Module 01, each trial held the same command for one second. This time you can pick a new acceleration every 0.2 s. A plan might accelerate for two samples, coast for one, then brake for two.

There are three choices at each of the five steps: −2, 0 or +2 m/s². Since each choice can be followed by any of the three at the next step, there are `3 × 3 × 3 × 3 × 3 = 243` candidate plans. Python's `itertools.product` generates the ordered combinations.

<fieldset class="quiz" data-answer="0" data-explanation="Each of the five slots can take any of the three acceleration choices.">
  <legend>Why are there more than three candidate plans?</legend>
  <label><input type="radio" name="mpc-04-1" value="0"> A different command can be chosen at every step.</label>
  <label><input type="radio" name="mpc-04-1" value="1"> Each command changes the sample time.</label>
  <label><input type="radio" name="mpc-04-1" value="2"> The marker moves after every command.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Score and select a plan

Simulate every candidate from the same starting state. Score its five future samples using Module 02's squared position error and speed penalty with weight 0.5. Keep the lowest total. The first entry in that winning sequence is the command the controller would apply now.

??? example "Python source for the search"
    ```python
    --8<-- "examples/04-brute-force-mpc/sequence-search/search_commands.py:search"
    ```

```bash
uv run python examples/04-brute-force-mpc/sequence-search/search_commands.py --save outputs/sequence-search.png
```

```text
Candidates: 243
Lowest-cost plan (m/s²): (2.0, 2.0, 2.0, 2.0, 2.0)
Total cost: 461.9664
First command: +2 m/s²
Saved outputs/sequence-search.png
```

![Gray candidate paths fan out from the starting point. The dashed winning path reaches 1 m in one second. Below, the winning command stays at +2 m/s² for all five samples.](images/sequence-search.png)

The highest acceleration wins at this starting state because the ball is far from the marker. The winning path gets to 1 m with a velocity of 2 m/s after one second. The score belongs to this one-second plan. Module 05 will repeat the search after applying one command.

<fieldset class="quiz" data-answer="1" data-explanation="Each candidate is scored over the same five future states, including both position and speed.">
  <legend>What decides which candidate wins?</legend>
  <label><input type="radio" name="mpc-04-2" value="0"> The position at the first future sample.</label>
  <label><input type="radio" name="mpc-04-2" value="1"> The sum of the five future sample costs.</label>
  <label><input type="radio" name="mpc-04-2" value="2"> The final velocity alone.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Exercise · Compare with staying at rest

Calculate the cost of the sequence `(0, 0, 0, 0, 0)` by hand and compare it with the winning cost. Then calculate how many sequences a ten-step horizon would require with the same three choices per step.

<fieldset class="quiz" data-answer="2" data-explanation="Each of ten slots has three independent choices, giving 3 to the power of 10.">
  <legend>How many plans are there with three actions and ten steps?</legend>
  <label><input type="radio" name="mpc-04-3" value="0"> 30</label>
  <label><input type="radio" name="mpc-04-3" value="1"> 486</label>
  <label><input type="radio" name="mpc-04-3" value="2"> 59,049</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

??? success "Numerical check"
    Staying at rest costs 100 per sample from the squared 10 m error, for a total of 500. The winning plan costs 38.0336 less. Ten steps require 59,049 candidates, or 243 times as many as five steps.

[Next · Receding horizon](../05-receding-horizon/index.md)
