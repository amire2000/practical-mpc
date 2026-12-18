# Syllabus

The course starts with a one-dimensional ball and builds toward trajectory tracking in a simulated quadcopter. Modules 01–09 are ready to run. Module 10 has runnable heater prediction and MPC tuning exercises, with later exercises planned. Modules 11–16 are planned.

## 01. Predict movement

Run [three predictions from the same state](modules/01-predict-movement/index.md) by holding one acceleration for five samples. Reproduce the position and velocity of the ball after one second for braking, coasting and accelerating.

## 02. Score trajectories

In [the trajectory scoring lab](modules/02-score-trajectories/index.md), add squared position error and weighted speed cost. Compare a ball that passes the marker at speed with one that stops just short. Find a weight that changes which trajectory scores better.

## [03. Prediction horizon](modules/03-prediction-horizon/index.md)

Plot predictions one, two and four seconds ahead. Explain how the sample period and number of steps determine the horizon.

## [04. Brute-force MPC](modules/04-brute-force-mpc/index.md)

Try three possible accelerations at each of five steps. Find the lowest-cost plan among 243 candidates and identify its first command.

## [05. Receding horizon](modules/05-receding-horizon/index.md)

Apply the first command, read the new state and plan again. Add a brief push and plot the old prediction alongside the revised plan.

## [06. PID versus MPC](modules/06-pid-versus-mpc/index.md)

Run both controllers on the same ball with the same initial state, sampling period and acceleration bounds. Compare overshoot, stopping error and decision time. Define tolerances for position and speed before measuring settling time.

## [07. Constraints](modules/07-constraints/index.md)

Bound acceleration and reject predictions that exceed the speed limit. Show the rejected paths and define what the simulator should do when no plan is feasible.

<a id="08-numerical-optimization"></a>

## [08. Build a ball controller with an MPC library](modules/08-mpc-library/index.md)

Use the same one-dimensional ball and target from the earlier modules with the `do-mpc` library. Define the ball model, sampling time, target-tracking objective and acceleration and speed limits, then run the library controller in a closed loop. Plot the ball state, target and applied acceleration, and compare the library controller with the Module 05 controller. This is the course’s first module that configures an established MPC library instead of implementing the planning loop itself.

## [09. Numerical optimization](modules/09-numerical-optimization/index.md)

In the [ball optimization lab](modules/09-numerical-optimization/ball-opti.md), start with one decision from the [Module 08 ball controller](modules/08-mpc-library/index.md). Use CasADi’s `Opti` interface to express the cost and limits directly and IPOPT to solve the problem. Match the initial state, model, horizon, weights and bounds. Check solver success and compare the first acceleration and the cost of the five future samples with do-mpc.

**[Adaptive cruise control](modules/09-numerical-optimization/adaptive-cruise.md).** What happens when a lead car slows down? Use CasADi to predict the gap between two simulated cars. Choose a desired gap based on speed, bound acceleration and braking, and penalize abrupt command changes. Apply the first command and measure again. Plot the actual and desired gaps and compare the minimum gap and largest acceleration change with two penalty settings.

**Optional solver comparisons.** Use [SciPy’s `minimize`](modules/09-numerical-optimization/ball-scipy.md) to solve the ball decision with Python functions for the cost and constraints. For the linear car model with a quadratic cost, use [CVXPY to express the problem and OSQP to solve it](modules/09-numerical-optimization/cruise-qp.md). Compare feasibility, first commands and solve times under matched conditions.

**Solver selection guide.** Start with the structure of your MPC problem.

- For smooth nonlinear dynamics, costs or constraints, start with **IPOPT** through CasADi. Use the ball lab to learn this interface before applying it to a nonlinear model. [CasADi documentation](https://web.casadi.org/docs/)
- For linear dynamics and constraints with a convex quadratic cost, start with **OSQP**. The cruise lab gives you a worked example of the same quadratic program solved by OSQP and IPOPT. [OSQP documentation](https://osqp.org/docs/solver/index.html)
- If you want to compare more quadratic programming solvers, consider **ProxQP**, **qpOASES**, **HiGHS** and **QRQP**. Check which plugins your CasADi installation provides. [CasADi solver plugins](https://web.casadi.org/api/html/db/d30/group__conic.html)

Keep the model, horizon, weights and limits fixed. Compare the first control command and maximum constraint violation at comparable accuracy. Try this on two matched cruise snapshots in the [IPOPT and OSQP exercise](modules/09-numerical-optimization/cruise-qp.md#exercise-compare-ipopt-and-osqp). For a controller running in a loop, compare median and worst observed solve times and count missed deadlines against the controller’s sample period.

## [10. Tuning](modules/10-tuning/index.md)

Reuse the do-mpc ball controller to isolate the effect of one setting at a time. Change the horizon or a position, speed or effort weight. Predict and measure the effect on settling time and control effort.

**[Heater control, from a metal block to a room](modules/10-tuning/heater-control/index.md).** Predict how a heated block warms and cools using one temperature state. Use do-mpc to track a temperature target under a heater power limit. Change the horizon and compare rise time, overshoot and energy use.

[Extend the model to room heating](modules/10-tuning/heater-control/03-schedule-room-heating.md). Use do-mpc to plan with outdoor temperature and electricity price forecasts. Compare the electricity bill and time outside the comfort range with and without advance notice of a cold spell and a price increase.

[Recover from a door opening](modules/10-tuning/heater-control/04-door-disturbance.md) and measure time outside the comfort range. Then [compare CasADi and CVXPY solver combinations](modules/10-tuning/heater-control/05-compare-solvers.md) on the same heater problem. An optional extension adds a wall temperature state.

**Optional lab · Connected water tanks.** Use do-mpc to predict how flow between two tanks changes with their water levels. Limit pump flow and respond to a sudden increase in demand. Plot both levels and measure recovery time and any overflow.

## 11. Two dimensions

Track a line and then a circle. Use do-mpc’s time-varying parameters to supply a target position and velocity for each future sample. Compare tracking error with a controller that holds the current target fixed across its prediction.

**Optional lab · Battery energy management.** Apply the same forecast idea to solar generation, demand and electricity prices. Use CVXPY and OSQP to schedule charging and discharging with linear energy balances and battery limits. Compare the bill with a simple charge-on-surplus rule using the same starting and ending charge.

## 12. State estimation

Hide the ball’s velocity and add repeatable noise to position readings. Compare differences between successive readings, a NumPy Kalman filter and do-mpc’s moving horizon estimator. The estimator fits a recent window of measurements to the motion model. First measure velocity error on the same recorded data. Then feed each estimate into the same controller and compare tracking error under the same noise sequence.

## 13. Nonlinear MPC

**Warehouse robot.** Predict how heading changes the motion of a differential-drive robot. Track a clear path, then add a circular obstacle. CasADi lets you express the turning motion and clearance constraint together. Use multiple shooting to connect each predicted state to the next through the motion model. Plot planned and executed paths and check minimum clearance between samples as well as at sample times.

**Optional lab · Pendulum swing-up.** Use CasADi to plan a torque-limited swing from hanging down to upright. Try two initial guesses for the torque sequence. Record solver success and plot the final angle error and angular speed to check whether the pendulum settles.

## 14. Vertical quadcopter

Simulate altitude, vertical speed and gravity. Verify hover before commanding an altitude change. Penalize thrust deviations from hover.

**Uncertain payload.** Use do-mpc to plan for several possible masses in one optimization. Compare this robust controller with one that assumes a single mass. Run both over the same simulated payloads and report altitude error, thrust-limit violations and decision time.

## 15. Planar quadcopter

Plan a sideways maneuver that starts and ends at hover. Use CasADi to model how pitch redirects thrust and to enforce pitch and thrust limits. Plot horizontal position, altitude, pitch and thrust. Check the final hover state and limits before moving to 3D.

**Optional lab · Real-time solver benchmark.** Reuse the Module 13 robot so the model stays familiar. Use acados to generate a solver for repeated control decisions. Compare it with CasADi and IPOPT on the same route with matching dynamics, limits and sample period. Measure typical and worst solve times, count missed control deadlines and compare tracking errors.

## 16. 3D quadcopter

Validate hover and smooth trajectory tracking in PyBullet. Deliver a simulation benchmark reporting tracking error, control effort, constraint violations and decision time for PID and MPC under the same initial conditions, disturbances and limits.

## Tools and prerequisites

Start with Python, Matplotlib and familiarity with PID. Use NumPy for numerical experiments. Module 08 introduces do-mpc and Module 09 opens up the optimization with CasADi and IPOPT. Install additional tools as each lab requires them. The capstone uses PyBullet to simulate the vehicle independently of the controller. For deeper theory, see the [advanced syllabus](advanced-syllabus.md).
