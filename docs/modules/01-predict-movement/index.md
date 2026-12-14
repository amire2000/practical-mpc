# Module 01 · Predict movement

## By the end, you will be able to

- Describe the ball's **[state](#read-the-state)** using position and velocity.
- Implement one **[constant-acceleration step](#advance-one-sample)** in Python.
- Compare three **[predictions](#run-the-experiment)** and verify their endpoints.

**Prerequisites** · Python functions and loops. The lab runs with Python 3.11 or later and `uv`.

---

## Read the state

A ball is rolling along a straight line toward a marker at **10 m**. It starts at **0 m** and moves toward the marker at **2 m/s**. You can brake, coast or accelerate. What would each command do over the next second? Before looking at the plots, sketch which command takes the ball farthest and which one brings it to rest.

Position tells you where the ball is. Signed velocity tells you how fast it is moving and in which direction. Together they form the **state**. If you see two balls at the same position, the one already rolling toward the marker will travel farther than the one at rest under the same acceleration.

<fieldset class="quiz" data-answer="position-and-velocity" data-explanation="Position sets the starting point and velocity determines how the ball is already moving.">
  <legend>Which measurements describe the ball's starting state?</legend>
  <label><input type="radio" name="mpc-01-state" value="position"> Position and marker location</label>
  <label><input type="radio" name="mpc-01-state" value="position-and-velocity"> Position and signed velocity</label>
  <label><input type="radio" name="mpc-01-state" value="velocity"> Signed velocity and marker location</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

Each curve starts at the same state at time zero. The next dot is the first prediction, at 0.2 s.

![Time plots from 0 to 1 second. The three paths reach 1, 2 and 3 metres, below the marker at 10 metres. Their final velocities are 0, 2 and 4 metres per second.](images/three-futures.png)

---

## Advance one sample

Use steps of **0.2 s**. During each step, hold acceleration constant and assume friction is zero. Position changes by the distance the ball would coast, plus the extra distance contributed by acceleration. Velocity changes by acceleration multiplied by the time step.

```text
next position = position + velocity × step time + ½ × acceleration × step time²
next velocity = velocity + acceleration × step time
```

For the first braking step, the ball starts at 0 m with velocity 2 m/s. The coasting part of the displacement is 0.40 m, and braking subtracts 0.04 m. At 0.2 s the ball is at **0.36 m** and its velocity is **1.6 m/s**. Start the second step from that new state.

<fieldset class="quiz" data-answer="forward-slower" data-explanation="Velocity stays positive throughout this sample, so the ball advances while its speed decreases.">
  <legend>What does the ball do in the first braking sample?</legend>
  <label><input type="radio" name="mpc-01-step" value="backward"> It moves backward as soon as the acceleration turns negative.</label>
  <label><input type="radio" name="mpc-01-step" value="stops"> It reaches zero velocity by the end of the sample.</label>
  <label><input type="radio" name="mpc-01-step" value="forward-slower"> It moves forward and slows down.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

---

## Run the experiment

The example keeps the acceleration fixed within each one-second trial and restarts all three trials from the same state.

??? example "Python source for the motion model and prediction"
    ```python
    --8<-- "examples/01-predict-movement/ball-on-a-line/predict_movement.py:prediction"
    ```

From the course directory, run the full example to open the Matplotlib view.

```bash
uv run python examples/01-predict-movement/ball-on-a-line/predict_movement.py
```

Use the **Marker (m)** slider to move the horizontal target line. To run without a graphical display, export the plot to a PNG.

```bash
uv run python examples/01-predict-movement/ball-on-a-line/predict_movement.py --save outputs/three-futures.png
```

```text
Initial state   p=0.00 m   v=2.00 m/s
Marker at 10 m   |   Five samples of 0.2 s
Brake      a=-2.0 m/s²   p=1.00 m   v=0.00 m/s
Coast      a=+0.0 m/s²   p=2.00 m   v=2.00 m/s
Accelerate a=+2.0 m/s²   p=3.00 m   v=4.00 m/s
Saved outputs/three-futures.png
```

![Time plots from 0 to 1 second. The three paths reach 1, 2 and 3 metres, below the marker at 10 metres. Their final velocities are 0, 2 and 4 metres per second.](images/three-futures.png)

Check the endpoints by hand. Over one second each trial gains the 2 m it would have coasted, plus or minus 1 m for acceleration or braking. Final velocity is the starting 2 m/s plus the acceleration multiplied by one second. Run the physics checks with `uv run pytest -q`.

<fieldset class="quiz" data-answer="same-start" data-explanation="Keeping the start and the sample period fixed lets you attribute the differences to the acceleration.">
  <legend>What makes the three predictions directly comparable?</legend>
  <label><input type="radio" name="mpc-01-trials" value="same-end"> All three end at the same position.</label>
  <label><input type="radio" name="mpc-01-trials" value="same-start"> They use the same starting state and sample period.</label>
  <label><input type="radio" name="mpc-01-trials" value="same-command"> The same acceleration is used in every trial.</label>
  <button type="button" class="quiz-check">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</fieldset>

!!! tip "Open the PNG from the terminal"
    On Linux, run this command from the course directory after exporting the plot. It opens the PNG in your default image viewer.

    ```bash
    xdg-open outputs/three-futures.png
    ```

---

## Exercise · Move the marker to 1 m

Predict which candidate reaches 1 m at rest and which candidates cross it while still moving. Then choose either way to check.

**Interactive plot.** From the course directory, run this command to open the Matplotlib window.

```bash
uv run --locked python examples/01-predict-movement/ball-on-a-line/predict_movement.py
```

Drag the **Marker (m)** slider below the velocity plot until it reads about **1 m**. Watch the red dotted line in the upper position plot move from 10 m to 1 m. Where each path meets that line, read the velocity at the same time in the lower plot.

**PNG export.** Set the marker to exactly 1 m with this command, then open `outputs/marker-at-1m.png`.

```bash
uv run --locked python examples/01-predict-movement/ball-on-a-line/predict_movement.py --target 1 --save outputs/marker-at-1m.png
```

On Linux, you can open the PNG with `xdg-open outputs/marker-at-1m.png`.

??? success "Numerical check"
    Braking arrives at 1 m with 0 m/s at the one-second endpoint. Coasting crosses 1 m at 0.5 s with a velocity of 2 m/s. Accelerating crosses a little earlier, at about 0.414 s with a velocity of about 2.83 m/s. If the goal is to pass the marker as early as possible, accelerating wins among these trials. If the goal is to stop on the marker, braking wins.

[Next · Score trajectories](../02-score-trajectories/index.md) introduces a cost to express the difference between those goals.
