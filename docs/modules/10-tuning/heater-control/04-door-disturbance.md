# Stage 4 · Recover from a door opening

By the end, you will be able to

- Add an [**unmodeled disturbance**](#1-disturb-the-simulated-room) to a simulated room.
- Measure [**comfort and recovery**](#2-run-and-read-the-graph) after the controller observes the disturbance.

Compare two runs of the Stage 3 forecast controller. In one, the door stays closed. In the other, it opens at hour 3 and closes 15 minutes later. The controller still receives the same outdoor temperature and electricity price forecasts in both runs.

---

## 1. Disturb the simulated room

When the door is open, subtract **2 kW** from the room's heat balance for one sample. This is an illustrative extra heat loss. Keep the prediction model unchanged.

```python
extra_loss = door_loss if sample == 12 else 0.0
temperatures.append(advance(temperature, power - extra_loss, outdoor))
```

1. At hour 3, MPC chooses about 3 kW to hold the room near 19 °C. The door opens after that command is chosen.
2. Over the next 15 minutes, the door removes an extra $2\times0.25=0.50$ kWh. With the room's heat capacity of 0.6 kWh/K, that lowers the next sample by $0.50/0.60\approx0.83$ °C compared with the closed-door run.
3. At hour 3.25, the door closes. MPC receives the lower temperature and replans. The first future temperature still has to meet the comfort bound.

The simulation records the electricity bill using the **applied heater power**. The extra heat loss changes the room temperature and represents no additional electrical load.

---

## 2. Run and read the graph

From the repository root, use the same course environment as Stage 3.

```sh
.venv/bin/python examples/10-tuning/heater-control/door_disturbance.py --save outputs/module10-door.svg
```

![The room temperature drops below 19 °C during the shaded door-open interval. The heater increases toward its 5 kW limit and the room returns to the comfort band at the next sample.](images/door-disturbance.svg)

| Measure | Door closed | Door opens |
| --- | ---: | ---: |
| Minimum room temperature | 19.00 °C | 18.17 °C |
| Sampled time below comfort | 0 min | 15 min |
| Time from first low sample to first sample back in band | — | 15 min |

The **gray band** marks the only interval when the door is open, from hour 3.00 to 3.25. The **red line** shows the entire run with the door event, including the time before the door opens and after it closes. The two runs overlap before hour 3.

| Interval | Door state | What happens |
| --- | --- | --- |
| 3.00–3.25 h | Open | The heater is still applying the earlier command of about 3 kW. Extra heat escapes through the door, and the room cools to 18.17 °C. |
| 3.25–3.50 h | Closed | MPC sees the low reading and raises heater power. With the extra door loss gone, the room warms back into the comfort band. |

The temperature rises **after the door closes**. The upper plot connects temperatures sampled every 15 minutes. The lower staircase shows the power held throughout each interval. Peak power in the disturbed run is 5.00 kW.

---

## Exercise

Predict what will happen if the extra loss rises to 3 kW. Run the same command with `--loss 3`.

??? success "Worked solution"
    The first disturbed temperature falls to about 17.75 °C. The required power to reach 19 °C in one sample is about 5.75 kW: 3 kW to add 1.25 °C in 15 minutes, plus 2.75 kW to offset the current outdoor heat loss. The 5 kW heater cannot meet that next-sample constraint, so the example reports an infeasible solve.

With a door sensor and an estimate of the heat loss, the controller could receive the current door state as a measured disturbance. If opening times were known ahead of time, it could use them in the horizon like the weather forecast.

---

## Checkpoints

<div class="quiz" data-answer="0" data-explanation="The disturbance is unmodeled, so only the simulated room loses extra heat.">
  <fieldset>
    <legend>Where is extra door heat loss applied?</legend>
    <p><a href="#1-disturb-the-simulated-room">Review the explanation</a></p>
    <label><input type="radio" name="04-question-1" value="0"> Only in the simulated room.</label>
    <label><input type="radio" name="04-question-1" value="1"> Only in the prediction model.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="1" data-explanation="The new measured temperature reveals the effect of the opening.">
  <fieldset>
    <legend>When can MPC first respond to the unexpected event?</legend>
    <p><a href="#1-disturb-the-simulated-room">Review the explanation</a></p>
    <label><input type="radio" name="04-question-2" value="0"> Before the door opens.</label>
    <label><input type="radio" name="04-question-2" value="1"> At the next measurement.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="0" data-explanation="Recovery is measured at the sample boundaries.">
  <fieldset>
    <legend>What does the recovery time measure here?</legend>
    <p><a href="#2-run-and-read-the-graph">Review the explanation</a></p>
    <label><input type="radio" name="04-question-3" value="0"> From the first low reading to the first reading back in band.</label>
    <label><input type="radio" name="04-question-3" value="1"> From the start of the whole simulation.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

[Previous · Schedule room heating](03-schedule-room-heating.md) · [Next · Compare solvers](05-compare-solvers.md)
