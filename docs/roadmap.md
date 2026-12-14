# Roadmap

## From prediction to feedback

Imagine parking a car. You need to predict where you will be after braking and how fast you will still be moving when you reach the stopping point. MPC makes that decision repeatedly using the latest state.

<iframe src="../diagrams/mpc-feedback.html" title="MPC feedback loop" height="364" style="display: block; width: 100%; max-width: 380px; margin-inline: auto; border: 0;"></iframe>

Applying one command and planning again is the **receding horizon** principle. A fresh measurement lets the controller revise the next plan after a disturbance.

| Modules | Milestone | Evidence |
| --- | --- | --- |
| 01–03 | Predict and score motion | Reproduce the three ball trajectories, compare scores and explain the effect of looking farther ahead. |
| 04–07 | Build a closed-loop MPC controller | Search discrete commands, replan after a push and benchmark against PID with shared limits. |
| 08–09 | Move from a library to a custom controller | Check one do-mpc decision with CasADi, then measure following distance in adaptive cruise control. |
| 10–12 | Tune and estimate | Manage heating costs, track moving targets and compare velocity estimates. Optional labs cover tanks and batteries. |
| 13 | Navigate with nonlinear MPC | Check warehouse robot clearance and optionally explore pendulum swing-up. |
| 14–16 | Evaluate a simulated quadcopter | Test uncertain payloads, plan a sideways maneuver and benchmark PID and MPC in PyBullet. An optional robot lab measures solver deadlines. |

Modules 01–09 are ready to run. Modules 10–16 are planned.

[Run the first experiment](modules/01-predict-movement/index.md) and use the [syllabus](syllabus.md) to see what each module builds. Keep the command, configuration, plot and one numerical observation for each experiment.

## Advanced syllabus

[Read the archived advanced MPC syllabus](advanced-syllabus.md) for the math-focused course plan.
