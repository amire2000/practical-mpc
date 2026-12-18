# Stage 2 · Track a temperature with MPC

By the end, you will be able to

- Configure a [**temperature tracking cost**](#2-set-the-target-cost-and-power-limits) and a [**heater power limit**](#2-set-the-target-cost-and-power-limits).
- [**Apply the first command and replan**](#3-apply-one-command-and-repeat) using the updated temperature.
- Compare two [**prediction horizons**](#4-run-both-horizons-and-read-the-graph) by measuring rise time, overshoot, and energy use.

Start with the same block at 20 °C. Bring it to 32 °C using a heater that can deliver 0–40 W. The controller can heat the block, but when it turns the heater off the block cools passively. Watch how early the controller backs off as it approaches the target.

---

## 1. Give do-mpc the heat balance

Reuse the [Stage 1 model](01-predict-temperature.md#heat-balance). One second at 40 W takes the block from 20 °C to 20.4 °C because the block initially loses no heat to the room. At the 32 °C target, the block loses 12 W. Holding it there requires about 12 W of heater power.

```python
--8<-- "examples/10-tuning/heater-control/track_temperature.py:model"
```

`set_variable` registers temperature as the state and power as the command. `set_rhs` gives the **next** temperature in this discrete model. The same `advance` function updates the simulated block in Step 3.

---

## 2. Set the target, cost, and power limits

### Track the temperature target

The target is **32 °C**. The controller evaluates each candidate power sequence by predicting the temperatures it would produce.

- **Stage cost.** At each predicted step before the end of the horizon, add $(T-32)^2$. A prediction of 30 °C costs 4, and 31 °C costs 1.
- **Terminal cost.** Apply the same formula to the last predicted temperature.

### Penalize large changes in power

Add $0.1(P_i-P_{i-1})^2$ when the power changes. Here $P_i$ is the proposed power at one step and $P_{i-1}$ is the power at the preceding step. For the first step, use the last applied command.

| Previous power | Proposed power | Change | Added cost |
| ---: | ---: | ---: | ---: |
| 10 W | 10 W | 0 W | 0 |
| 10 W | 20 W | 10 W | 10 |
| 10 W | 30 W | 20 W | 40 |

Doubling the change quadruples its cost. When two plans track the target similarly, the controller favors the one with smoother power changes. Holding 10 W still uses energy, which the experiment measures separately.

### Set the power bounds and horizon

Every planned command must stay within **0–40 W**. Each command lasts **one second**, so a five-step horizon looks five seconds ahead and a thirty-step horizon looks thirty seconds ahead. Both controllers replan every second.

```python
--8<-- "examples/10-tuning/heater-control/track_temperature.py:controller"
```

do-mpc combines the model, objective, and power bounds into an optimization problem. When you call `make_step` with the current temperature, IPOPT solves for the power sequence and do-mpc returns its first setting.

---

## 3. Apply one command and repeat

![Temperature target enters the controller. The heater power goes to the block, and the measured temperature returns to the controller.](images/control-loop.svg)

Each time `make_step` receives the current temperature, it solves the horizon problem and returns the first power setting. Apply that setting for one second with `advance`, then pass the updated temperature into the next solve. Both runs start at 20 °C with the heater off. The example checks the solver status and power bounds before advancing the block.

```python
--8<-- "examples/10-tuning/heater-control/track_temperature.py:feedback"
```

---

## 4. Run both horizons and read the graph

From the repository root, use the course environment with do-mpc and Matplotlib installed as in [Module 08](../../08-mpc-library/index.md).

```sh
.venv/bin/python examples/10-tuning/heater-control/track_temperature.py --save outputs/module10-heater.svg
```

![Temperature and power over 120 seconds. The 30-second horizon backs off power earlier and overshoots the 32 °C target by less than the five-second horizon.](images/horizon-comparison.svg)

Read the lower panel first. The longer horizon sees farther into the warming response and starts reducing power earlier. In the upper panel that shows up as less overshoot, at the cost of taking one additional second to first reach 31.5 °C.

| Horizon | First reaches 31.5 °C | Overshoot above 32 °C | Heater energy over 120 s |
| --- | ---: | ---: | ---: |
| 5 s | 35 s | 1.54 °C | 2441 J |
| 30 s | 36 s | 0.16 °C | 2431 J |

Energy is the sum of each applied power multiplied by its one-second duration. The small difference here is specific to these settings and this run.

---

## Exercise

Predict what happens if you change the short horizon from 5 to 30 in `main`, keeping the other run and all settings fixed. Run it and compare both panels and the printed results.

??? success "Worked solution"
    The curves overlap and the printed measures match because both controllers now receive the same model, weights, limits, horizon, and starting conditions. Restore the five-second horizon to recover the original comparison.

---

## Checkpoints

<div class="quiz" data-answer="a" data-explanation="Each command still lasts one second.">
  <fieldset>
    <legend>What does a thirty-step horizon change?</legend>
    <p><a href="#set-the-power-bounds-and-horizon">Review prediction horizon</a></p>
    <label><input type="radio" name="heater-mpc-1" value="a"> How far ahead the controller predicts</label>
    <label><input type="radio" name="heater-mpc-1" value="b"> How long each command is held</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="a" data-explanation="The penalty uses the difference between consecutive commands.">
  <fieldset>
    <legend>What does the input penalty discourage?</legend>
    <p><a href="#penalize-large-changes-in-power">Review the input penalty</a></p>
    <label><input type="radio" name="heater-mpc-2" value="a"> Large changes between power settings</label>
    <label><input type="radio" name="heater-mpc-2" value="b"> All nonzero power settings equally</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="a" data-explanation="The controller replans from the current state.">
  <fieldset>
    <legend>What goes into the next solve?</legend>
    <p><a href="#3-apply-one-command-and-repeat">Review the feedback loop</a></p>
    <label><input type="radio" name="heater-mpc-3" value="a"> The updated temperature</label>
    <label><input type="radio" name="heater-mpc-3" value="b"> The final predicted temperature from the old plan</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

[Previous · Predict temperature](01-predict-temperature.md) · [Next · Schedule room heating](03-schedule-room-heating.md)
