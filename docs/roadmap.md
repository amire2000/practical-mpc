# Roadmap

## From prediction to feedback

Imagine parking a car. You need to predict where you will be after braking and how fast you will still be moving when you reach the stopping point. MPC makes that decision repeatedly using the latest state.

<iframe src="../diagrams/mpc-feedback.html" title="MPC feedback loop" height="364" style="display: block; width: 100%; max-width: 380px; margin-inline: auto; border: 0;"></iframe>

Applying one command and planning again is the **receding horizon** principle. A fresh measurement lets the controller revise the next plan after a disturbance.

| Modules | Milestone | Evidence |
| --- | --- | --- |
| 01–03 | Predict and score motion | Reproduce the three ball trajectories, compare scores and explain the effect of looking farther ahead. |
| 04–07 | Build a closed-loop MPC controller | Search discrete commands, replan after a push and benchmark against PID with shared limits. |
| 08–12 | Extend the controller | Optimize continuous inputs, tune costs, track a path and estimate state from noisy measurements. |
| 13–15 | Evaluate a simulated quadcopter | Check hover, build up to 3D tracking and compare MPC with PID under identical conditions. |

[Run the first experiment](modules/01-predict-movement/index.md) and use the [syllabus](syllabus.md) to see what each module builds. Keep the command, configuration, plot and one numerical observation for each experiment.

## Advanced syllabus

[Read the archived advanced MPC syllabus](advanced-syllabus.md) for the math-focused course plan.
