# Practical Model Predictive Control with Python

- **State** is the information the model needs to predict motion. For the ball, it is position in metres and signed velocity in metres per second.
- **Command** is the input applied during one sample. In the first lab it is acceleration in metres per second squared.
- **Prediction** is the future state trajectory obtained by simulating a candidate command sequence from the current state.
- **Prediction horizon** is the span of future samples evaluated together.
- **Reference** is the intended state or path, such as a marker with a desired speed of zero.
- **Cost** scores a prediction. MPC chooses the lowest-cost feasible sequence, applies its first command, then measures and plans again.
- **Decision variables** are the quantities a solver can choose. In Module 09, these are the future acceleration commands.
- **Following gap** is the distance between the lead car’s rear bumper and the following car’s front bumper, in metres. The desired gap adds a standstill distance to the following car’s speed multiplied by the time headway.
