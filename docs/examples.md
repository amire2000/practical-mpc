# Course examples

Modules 01–09 have implemented examples. Module 10 also has a heater prediction playground and runnable heating experiments. Later exercises are listed as planned. See the [syllabus](syllabus.md) for learning goals and course order.

## Implemented examples

| Module | Example | How it works | Tools |
| --- | --- | --- | --- |
| [01](modules/01-predict-movement/index.md) | Predict a ball’s movement | Update position and velocity at each sample for braking, coasting and accelerating. | Python, Matplotlib |
| [02](modules/02-score-trajectories/index.md) | Score ball trajectories | Add squared position error and weighted squared speed to rank predictions. | Python, Matplotlib |
| [03](modules/03-prediction-horizon/index.md) | Compare prediction horizons | Plot the same motion model over 1, 2 and 4 seconds to see how far each prediction looks ahead. | Python, Matplotlib |
| [04](modules/04-brute-force-mpc/index.md) | Search for the best command sequence | Generate 243 sequences from three acceleration choices over five steps. Simulate and score each sequence to select the cheapest plan. | Python’s `itertools`, Matplotlib |
| [05](modules/05-receding-horizon/index.md) | Recover from a push | Apply the first command, read the updated state and replan. Animate how the plan changes after a push. | Python, Matplotlib animation |
| [06](modules/06-pid-versus-mpc/index.md) | Compare PID and MPC on the same ball | Run both controllers with the same limits and compare overshoot, stopping error, settling and decision time. | Python’s `time` and `statistics`, Matplotlib |
| [07](modules/07-constraints/index.md) | Control the ball under a speed limit | Reject plans that exceed the limit. If no plan is feasible, choose the allowed command that best reduces the next sample’s speed. | Python, Matplotlib |
| [08](modules/08-mpc-library/index.md) | Build a ball controller with do-mpc | Configure the discrete model, cost, horizon and bounds. Solve at each sample and compare the resulting trajectory with the Module 05 controller. | do-mpc with IPOPT, NumPy, Matplotlib |
| 09 | [Optimize one ball control decision](modules/09-numerical-optimization/ball-opti.md) | Express the same model, cost and limits as Module 08 with `Opti`. Compare the first acceleration and predicted cost. | CasADi, IPOPT |
| 09 | [Adaptive cruise control](modules/09-numerical-optimization/adaptive-cruise.md) | Predict the gap when the lead car slows. Bound acceleration and braking and penalize abrupt command changes. | CasADi |
| 09 | [Alternative ball optimizer (optional)](modules/09-numerical-optimization/ball-scipy.md) | Express the cost and constraints as Python functions and solve with `minimize`. | SciPy |
| 09 | [Cruise control solver comparison (optional)](modules/09-numerical-optimization/cruise-qp.md) | Express the linear car model and quadratic cost as a quadratic program. Compare feasibility, commands and solve times. | CVXPY, OSQP |
| 10 | [Predict a heated block’s temperature](modules/10-tuning/heater-control/01-predict-temperature.md) | Apply a preset heater power, then predict passive cooling. | JavaScript, Python |
| 10 | [Track temperature with MPC](modules/10-tuning/heater-control/02-track-temperature.md) | Compare two horizons using temperature, applied power, and energy use. | do-mpc, Matplotlib |
| 10 | [Schedule room heating](modules/10-tuning/heater-control/03-schedule-room-heating.md) | Compare weather and price forecasts with holding current conditions. Measure the bill and comfort. | do-mpc, Matplotlib |
| 10 | [Recover from a door opening](modules/10-tuning/heater-control/04-door-disturbance.md) | Add unexpected heat loss and measure comfort and recovery. | do-mpc, Matplotlib |
| 10 | [Compare heater solvers](modules/10-tuning/heater-control/05-compare-solvers.md) | Compare CasADi + IPOPT, CasADi + OSQP, and CVXPY + OSQP on the same heater problem. | CasADi, CVXPY, IPOPT, OSQP, Matplotlib |

## Planned examples

| Module | Example | Planned implementation | Planned tools |
| --- | --- | --- | --- |
| 10 | Tune the ball controller | Change one horizon or cost setting at a time and measure settling and control effort. | do-mpc |
| 10 | Heater control, from a metal block to a room | Model heat stored in a wall. | do-mpc (optional) |
| 10 | Connected water tanks (optional) | Predict flow between two tanks and adjust the pump after demand rises. Measure recovery and overflow. | do-mpc |
| 11 | Track a line and a circle | Give the controller a target position and velocity for each future sample. Compare tracking error against a fixed target across the horizon. | do-mpc |
| 11 | Battery energy management (optional) | Schedule charging and discharging using forecasts for solar generation, demand and electricity prices. | CVXPY, OSQP |
| 12 | Estimate the ball’s missing velocity | Compare successive position differences, a Kalman filter and moving horizon estimation on the same noisy measurements. | NumPy, do-mpc |
| 13 | Guide a warehouse robot around an obstacle | Model differential-drive turning, connect predicted states with multiple shooting, and check obstacle clearance along the path. | CasADi |
| 13 | Pendulum swing-up (optional) | Optimize a torque-limited swing to upright and compare how two starting guesses affect the solve. | CasADi |
| 14 | Hover and change altitude | Simulate gravity and vertical motion, verify hover, and penalize thrust deviations from hover. | Controller library open |
| 14 | Handle an uncertain payload | Optimize thrust across several possible masses and compare altitude error, thrust-limit violations and solve time. | do-mpc |
| 15 | Move a quadcopter sideways | Model how pitch redirects thrust. Plan a sideways move that starts and ends at hover within pitch and thrust limits. | CasADi |
| 15 | Benchmark real-time solvers (optional) | Run the warehouse robot on the same route with both solvers. Compare solve times, missed deadlines and tracking errors. | acados, CasADi, IPOPT |
| 16 | Track a 3D quadcopter trajectory | Simulate hover and smooth trajectory tracking. Compare PID and MPC under matched disturbances and limits. | PyBullet for simulation. MPC backend open. |

## How the tools fit together

- **Python and Matplotlib** handle the motion model, planning logic and plots in Modules 01–07. Module 08 uses NumPy arrays to pass the ball’s state to do-mpc.
- **do-mpc** builds the MPC problem from a model, objective, horizon and bounds. Module 08 uses IPOPT through do-mpc. Module 09 expresses the optimization directly with CasADi and solves it with IPOPT.
- **SciPy** provides a general-purpose optimizer for the optional ball comparison. **CVXPY** describes the quadratic problems that **OSQP** solves in the cruise control and battery labs.
- **acados** generates a solver for the planned real-time benchmark. **PyBullet** simulates the 3D quadcopter independently of its controller.
