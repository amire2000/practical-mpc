# Stage 1 · Predict temperature

By the end, you will be able to

- Use a [**heat balance**](#heat-balance) to predict the next temperature sample.
- Explain [**passive cooling**](#playground) after the heater switches off.

A 20 W heater warms a metal block from room temperature. Predict how warm it gets after one minute, then watch it cool for another minute.

---

## Heat balance

The heater adds energy to the block. When the block is warmer than the room, heat flows out. The difference between those two rates determines how fast the temperature changes.

### Heat loss and temperature change

The model assumes that heat loss grows in proportion to the temperature difference.

$$
P_{\mathrm{loss}} = k(T-T_{\mathrm{room}})
$$

Here $T$ is the block temperature, $T_{\mathrm{room}}$ is room temperature, and $k=1\,\mathrm{W/K}$ is the heat-loss coefficient. A difference of 1 °C is the same size as a difference of 1 K. The heat loss is in watts, or joules per second.

The **heat balance** relates net power to the rate of temperature change.

$$
C\frac{dT}{dt} = P_{\mathrm{heater}} - k(T-T_{\mathrm{room}})
$$

The block's thermal capacity $C=100\,\mathrm{J/K}$ means that storing 100 J raises its temperature by 1 °C. If the heater supplies exactly as much power as the block loses, the net power is zero and the temperature stays steady.

---

### From the equation to Python

For one simulation step of length $\Delta t$, estimate heat loss using the temperature $T_n$ at the start of the step. This is the forward Euler update.

$$
T_{n+1} = T_n + \frac{\Delta t}{C}
\left[P_n - k(T_n-T_{\mathrm{room}})\right]
$$

At **25 °C** in a **20 °C** room, the block loses $1\times(25-20)=5\,\mathrm W$.

- **Heater on at 20 W.** The block gains $20-5=15\,\mathrm W$. Over one second it stores 15 J, so the next temperature is $25+15/100=25.15\,{}^\circ\mathrm C$.
- **Heater off at 0 W.** Starting from the same 25 °C, the block loses 5 J over one second, so the next temperature is $25-5/100=24.95\,{}^\circ\mathrm C$. Each later step recalculates the loss, which gets smaller as the block cools.

The Python example computes the heat loss from the current temperature on each pass. Its sample duration is one second, so the factor $\Delta t$ has the numerical value 1 in the code.

```python
--8<-- "examples/10-tuning/heater-control/predict_temperature.py:model"
```

---

## Playground

Change the power or the time the heater stays on. The dashed line marks switch-off, when passive cooling starts. Each run starts at 20 °C and includes 60 seconds of cooling.

<form id="heater-playground">
  <label>Heater power (W) <input type="number" name="power" min="0" max="40" step="1" value="20" required></label>
  <label>Heating duration (s) <input type="number" name="duration" min="0" max="120" step="1" value="60" required></label>
  <button type="submit" class="md-button md-button--primary" disabled>Plot temperature</button>
  <p><output aria-live="polite">At switch-off: 29.1 °C. After cooling: 25.0 °C.</output></p>
</form>
<svg id="heater-curve" viewBox="0 0 560 215" role="img" aria-label="Temperature over time. The dashed line marks heater switch-off. The readout gives temperatures at switch-off and after cooling." style="width:100%;max-width:560px">
  <path d="M45 30V180H520" fill="none" stroke="currentColor"/>
  <g fill="currentColor" font-size="14">
    <text x="4" y="34">50 °C</text><text x="4" y="184">20 °C</text>
    <text x="45" y="205">0 s</text><text x="520" y="205" text-anchor="end" data-end>120 s</text>
  </g>
  <line x1="282.5" x2="282.5" y1="30" y2="180" data-switch stroke="currentColor" stroke-dasharray="5 5"/>
  <polyline points="45,180 104.4,166 163.8,154 223.1,143.6 282.5,134.7 341.9,141 401.3,146.5 460.6,151.2 520,155.2" fill="none" stroke="#bf4520" stroke-width="3"/>
</svg>
<noscript>The chart and readout show the default run. Enable JavaScript to change the inputs.</noscript>

From the repository root, run the same model in Python.

```sh
.venv/bin/python examples/10-tuning/heater-control/predict_temperature.py
```

Expect 29.1 °C at switch-off and 25.0 °C after cooling. The block stays above room temperature because it loses heat more slowly as its temperature approaches the room's.

---

## Exercise

Predict what doubling the power to 40 W does to the temperature rise above room temperature after 60 seconds. Run both power settings and compare.

??? success "Worked solution"
    The rise doubles from about 9.1 °C to 18.1 °C, so switch-off occurs at about 38.1 °C. The model is linear in power and in the temperature difference from the room.

---

## Checkpoints

<div class="quiz" data-answer="a" data-explanation="Heat loss depends on the 5 °C difference from the room.">
  <fieldset>
    <legend>How much power does the block lose at 25 °C?</legend>
    <p><a href="#heat-loss-and-temperature-change">Review heat loss</a></p>
    <label><input type="radio" name="heater-q1" value="a"> 5 W</label>
    <label><input type="radio" name="heater-q1" value="b"> 25 W</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="a" data-explanation="Heat still flows to the cooler room.">
  <fieldset>
    <legend>What happens when a warmer block has zero heater power?</legend>
    <p><a href="#playground">Review passive cooling</a></p>
    <label><input type="radio" name="heater-q2" value="a"> It cools toward room temperature.</label>
    <label><input type="radio" name="heater-q2" value="b"> Its temperature stays fixed.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

<div class="quiz" data-answer="a" data-explanation="This stage predicts the response to a fixed schedule.">
  <fieldset>
    <legend>When does the playground choose the heater power?</legend>
    <p><a href="#playground">Review the preset heater schedule</a></p>
    <label><input type="radio" name="heater-q3" value="a"> The learner sets it before the run.</label>
    <label><input type="radio" name="heater-q3" value="b"> A controller chooses it at every sample.</label>
  </fieldset>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

[Prerequisite · Heater control overview](index.md) · [Next stage · Track a target with MPC](02-track-temperature.md)
