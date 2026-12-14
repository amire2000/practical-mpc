# Scoring the ball's predictions

Created 2026-12-14. Status: adopted.

[Module 02](../../docs/modules/02-score-trajectories/index.md) introduces the sample cost and the sum used later to evaluate command sequences. Its [lab](../../examples/02-score-trajectories/ball-cost/README.md) imports the existing one-second predictions so the simulation stays identical across lessons.

- Place the marker at 1.5 m. Coasting passes the marker at 2 m/s, while braking stops 0.5 m short.
- Sum squared position error and weighted squared velocity over the five future samples. The shared starting state is outside the prediction sum.
- Compare a speed weight of zero with the practical roadmap's default of 0.5. Keep the marker, motion and sampling fixed to isolate the effect of the weight.
- Plot position along with the two contributions to each score. Print the cheapest of the three fixed-command predictions, with sequence search and feedback coming in later modules.
