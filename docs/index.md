# Practical Model Predictive Control with Python

Build a controller that predicts what a system will do before choosing its next command. Start with a ball rolling toward a marker. Work toward a PyBullet benchmark that compares MPC and PID on the same simulated quadcopter.

## What is an MPC controller?

Model predictive control (MPC) uses the current state to plan a sequence of commands over a short window into the future. For the ball, the state is its position and velocity, and each command is an acceleration.

- **Prediction model** simulates where the ball will go for a proposed sequence of accelerations.
- **Prediction horizon** sets how far ahead to look. Five steps of 0.2 s give a one-second horizon.
- **Cost function** gives each prediction a score. A ball far from the marker or still moving quickly gets a higher cost in this course.
- **Constraints** set the allowed accelerations and speeds.
- **Optimizer** finds the lowest-cost plan among the plans that satisfy the constraints.

The controller applies only the first command, reads the new state, and plans again. This is called a **receding horizon**. See the [feedback loop on the roadmap](roadmap.md#from-prediction-to-feedback).

<iframe src="diagrams/mpc-building-blocks.html" title="MPC building blocks and feedback" height="208" style="display: block; width: 100%; max-width: 664px; margin-inline: auto; border: 0;"></iframe>

## Ball playground

**Try to find a command that brings the ball to the target at rest.** Each candidate starts at 0 m and 2 m/s and holds one acceleration. With the default settings, braking reaches the 1 m target at 0 m/s. Coasting and accelerating both pass it while still moving.

<div class="ball-playground" id="ball-playground-demo">
  <form class="ball-controls" aria-label="Prediction settings">
    <div>
      <label for="ball-steps">Prediction steps</label>
      <input id="ball-steps" name="steps" aria-describedby="ball-steps-range" type="number" min="1" max="40" step="1" value="5" required>
      <small id="ball-steps-range">1 to 40</small>
    </div>
    <div>
      <label for="ball-dt">Step time (s)</label>
      <input id="ball-dt" name="dt" aria-describedby="ball-dt-range" type="number" min="0.05" max="1" step="0.01" value="0.2" required>
      <small id="ball-dt-range">0.05 to 1 s</small>
    </div>
    <div>
      <label for="ball-target">Target position (m)</label>
      <input id="ball-target" name="target" aria-describedby="ball-target-range" type="number" min="-20" max="20" step="0.1" value="1" required>
      <small id="ball-target-range">−20 to 20 m</small>
    </div>
    <button type="submit" class="md-button md-button--primary" disabled>Play predictions</button>
  </form>
  <p class="ball-readouts"><output data-horizon aria-live="polite"></output> <output data-playback aria-live="off"></output></p>
  <canvas role="img" aria-label="Position over time for braking, coasting, and accelerating, with a horizontal target line. The table below gives each final state."></canvas>
  <table class="ball-results">
    <caption>Predicted final state</caption>
    <thead><tr><th scope="col">Candidate</th><th scope="col">Position (m)</th><th scope="col">Velocity (m/s)</th></tr></thead>
    <tbody>
      <tr data-trial="brake"><th scope="row"><span class="ball-key" aria-hidden="true"></span>Brake (−2 m/s²)</th><td>1</td><td>0</td></tr>
      <tr data-trial="coast"><th scope="row"><span class="ball-key" aria-hidden="true"></span>Coast (0 m/s²)</th><td>2</td><td>2</td></tr>
      <tr data-trial="accelerate"><th scope="row"><span class="ball-key" aria-hidden="true"></span>Accelerate (+2 m/s²)</th><td>3</td><td>4</td></tr>
    </tbody>
  </table>
  <noscript>JavaScript is required to play or change the predictions. The table shows the default results.</noscript>
</div>

### How to tune the prediction

- **Prediction steps** sets the number of future samples. **Step time** sets the time between them. Multiply them to get the **prediction horizon**. For example, 5 steps × 0.2 s gives 1 s. If you halve the step time and double the step count, you look equally far ahead with more samples.
- **Target position** moves the horizontal line. The candidates keep their assigned accelerations throughout the prediction. Use the final-state table to look for a position at the target and a velocity near zero.
- **Try a farther target.** Set the target to 10 m. With 5 steps at 0.2 s, even the fastest candidate reaches only 3 m. Increase to 25 steps at 0.2 s and play again. Coasting now reaches 10 m, still moving at 2 m/s. Reaching a distant target and stopping there calls for a sequence of commands that can change over time.

Follow the [roadmap](roadmap.md) for milestones and the [syllabus](syllabus.md) for experiments and completion checks.
