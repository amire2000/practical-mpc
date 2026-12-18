# Stage 3 · Schedule room heating

By the end, you will be able to

- Model room heat loss with a [**changing outdoor temperature**](#1-predict-the-room-temperature).
- Give do-mpc [**weather and price forecasts**](#3-pass-forecasts-to-do-mpc) for each future sample.
- Compare two controllers by [**electricity cost and comfort**](#5-read-the-results).

It is cheap to heat now, but electricity will cost more when the weather turns colder. Can the controller warm the room ahead of time and use that stored heat later? Both runs start at 20 °C. Both must keep the room between 19 and 22 °C with a heater limited to 5 kW.

---

## 1. Predict the room temperature

Use the heat balance from [Stage 1](01-predict-temperature.md#heat-balance), with the room as the state and the outdoors as the source of heat loss. Each sample lasts 15 minutes, or 0.25 hours. Using kW for power and hours for time gives energy in kWh.

$$
T_{i+1} = T_i + \frac{\Delta t}{C}
\left[P_i - k(T_i-T_{\mathrm{out},i})\right]
$$

| Symbol | Meaning | Value or unit |
| --- | --- | --- |
| $T_i$ | Indoor temperature at sample $i$ | °C |
| $T_{\mathrm{out},i}$ | Outdoor temperature at sample $i$ | °C |
| $P_i$ | Heater power held during sample $i$ | 0–5 kW |
| $k$ | Heat loss per degree of temperature difference | 0.2 kW/K |
| $C$ | Effective heat capacity of the room | 0.6 kWh/K |
| $\Delta t$ | Sample duration | 0.25 h |

At 20 °C inside and 12 °C outside, the room loses $0.2(20-12)=1.6$ kW. With the heater off, the model loses $1.6\times0.25=0.4$ kWh over one sample. Dividing by the heat capacity gives a drop of about 0.67 °C.

```python
--8<-- "examples/10-tuning/heater-control/schedule_room_heating.py:model"
```

---

## 2. Set comfort limits and electricity cost

Stage 2 tracked one temperature. Here, **any temperature from 19 to 22 °C is acceptable**. The controller can move within that band to shift demand to cheaper hours. Heater power is bounded between 0 and 5 kW. The temperature bounds apply through the final predicted state.

The cost of one sample is

$$
\text{cost}_i = \text{price}_i \times P_i \times \Delta t
$$

Running at 4 kW for 15 minutes uses 1 kWh. That costs $0.10 at the low rate or $0.50 at the high rate. The objective sums this cost over the horizon. The terminal cost is zero because the final state already has to satisfy the comfort limits.

---

## 3. Pass forecasts to do-mpc

Both controllers look eight steps ahead, or **two hours**. They differ only in how they fill those future slots.

| Elapsed time | Actual outdoor temperature | Actual price |
| --- | ---: | ---: |
| 0–2 h | 12 °C | $0.10/kWh |
| 2–4 h | 4 °C | $0.50/kWh |
| 4–6 h | 12 °C | $0.10/kWh |

- **Hold current conditions.** Repeat the current outdoor temperature and price across the horizon. Update both when the next sample arrives.
- **Use forecast.** Fill each slot with the scheduled weather and price for that future sample.

do-mpc uses `_tvp` for a **time-varying parameter**, a value supplied to the prediction. `get_tvp_template` allocates a slot for each prediction step plus the terminal sample. `set_tvp_fun` registers the function that fills the template before each solve. The controller chooses heater power, while the scenario supplies the outdoor temperature and price.

```python
--8<-- "examples/10-tuning/heater-control/schedule_room_heating.py:forecast"
```

---

## 4. Apply one command and replan

Pass the measured room temperature to `make_step`. Apply the returned power for one interval. Update the simulated room using the **actual outdoor temperature**, and calculate the bill using the **actual price**. Both runs experience the same cold spell and tariff, even when their predictions differ.

```python
--8<-- "examples/10-tuning/heater-control/schedule_room_heating.py:feedback"
```

The example stops if IPOPT reports failure or returns power outside the configured limits. If you change the scenario, check whether the heater can maintain the lower comfort bound during the cold spell. For example, at 19 °C indoors and 4 °C outdoors, holding temperature needs $0.2(19-4)=3$ kW.

---

## 5. Read the results

Run from the repository root with the same course environment as [Stage 2](02-track-temperature.md#4-run-both-horizons-and-read-the-graph).

```sh
.venv/bin/python examples/10-tuning/heater-control/schedule_room_heating.py --save outputs/module10-room.svg
```

![Four aligned panels compare room temperature, heater power, outdoor temperature, and electricity price. The forecast controller heats ahead of the cold, expensive period between hours two and four.](images/room-heating.svg)

1. Start with the bottom two panels. At hour 2, the outdoor temperature falls and the price rises.
2. Look at the heater power before hour 2. The forecast controller puts more heat into the room while power is cheap.
3. Follow the room temperature through the expensive period. The forecast controller can let the room cool toward the lower comfort bound before it needs to buy as much heat.

| Controller | Six-hour electricity bill | Sampled time outside comfort |
| --- | ---: | ---: |
| Hold current conditions | $3.507 | 0 min |
| Use forecast | $2.911 | 0 min |

The forecast saves about **17%** in this simulated scenario. Comfort is checked at each 15-minute sample boundary. The exercise assumes a perfect synthetic forecast and a room represented by a single temperature.

---

## Exercise

Predict what happens to the forecast advantage if electricity costs $0.10/kWh throughout the run while the weather still changes. Change the cold-period price in `conditions`, then rerun both cases.

??? success "Worked solution"
    With a flat tariff, there is no cheaper period to shift heating into. Carrying extra heat also increases the loss through the room model. Both controllers can wait and heat as needed to stay at the lower edge of the comfort range in this scenario, so the bills should match to the displayed precision.

---

## Checkpoints

<div class="quiz" data-answer="0" data-explanation="A larger indoor-to-outdoor temperature difference increases heat loss.">
  <fieldset>
    <legend>What changes in the room model when outdoor air gets colder at the same indoor temperature?</legend>
    <p><a href="#1-predict-the-room-temperature">Review the heat balance</a></p>
    <label><input type="radio" name="room-quiz-1" value="0"> Heat loss increases.</label>
    <label><input type="radio" name="room-quiz-1" value="1"> Heat capacity increases.</label>
    <label><input type="radio" name="room-quiz-1" value="2"> The power limit increases.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="1" data-explanation="Weather and price are supplied for each horizon slot. The solver chooses heater commands.">
  <fieldset>
    <legend>What goes into the forecast template?</legend>
    <p><a href="#3-pass-forecasts-to-do-mpc">Review forecast slots</a></p>
    <label><input type="radio" name="room-quiz-2" value="0"> Future heater commands.</label>
    <label><input type="radio" name="room-quiz-2" value="1"> Weather and price values for future samples.</label>
    <label><input type="radio" name="room-quiz-2" value="2"> Only the current room temperature.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="2" data-explanation="Both runs pay the actual rate for each applied interval.">
  <fieldset>
    <legend>Which electricity price is used to calculate the bill?</legend>
    <p><a href="#4-apply-one-command-and-replan">Review how the bill is measured</a></p>
    <label><input type="radio" name="room-quiz-3" value="0"> The lowest forecast price.</label>
    <label><input type="radio" name="room-quiz-3" value="1"> The average horizon price.</label>
    <label><input type="radio" name="room-quiz-3" value="2"> The actual price when the command is applied.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

[Previous · Track temperature](02-track-temperature.md) · [Next · Door disturbance](04-door-disturbance.md)
