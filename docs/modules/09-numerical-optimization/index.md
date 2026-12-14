# Module 09 · Numerical optimization

By the end, you will be able to

- Formulate a **[bounded optimization problem](#what-is-numerical-optimization)** and check its first command against do-mpc.
- Replan a **[following gap](#choose-a-lab)** when a simulated lead car brakes.
- Compare **[numerical optimization libraries](#choose-a-lab)** on matched problems.

The ball in Module 08 starts at rest and needs to reach a marker 10 m away. Use the same physics and limits to build the optimization explicitly. Then use the same method to control the bumper gap between two cars when the lead car slows down.

---

## What is numerical optimization?

**Numerical optimization** uses a computational method to find values that minimize a cost while satisfying constraints. For the ball, the **decision variables** are five acceleration commands, one for each step. The motion model predicts the ball’s position and speed for any proposed sequence. The **cost** penalizes distance from the marker and speed over those five predictions. The **bounds** limit each command to ±2 m/s² and each predicted velocity to ±2 m/s.

In [Module 04](../04-brute-force-mpc/index.md), you scored 243 sequences built from three preset accelerations. Here the solver can choose any acceleration in the allowed interval at each step. In Module 08, do-mpc set up the problem for you. In the first lab, you define the commands, cost, and bounds yourself and compare the resulting plan with do-mpc.

---

## Choose a lab

- [Ball optimization with CasADi](ball-opti.md) uses Opti and IPOPT to reproduce the first do-mpc decision.
- [Adaptive cruise control](adaptive-cruise.md) measures how the command-change weight affects acceleration and the following gap, the distance between the two cars’ bumpers.
- [Ball solver comparison with SciPy](ball-scipy.md) is an optional lab that passes Python cost and constraint functions to SLSQP.
- [Cruise solver comparison with CVXPY and OSQP](cruise-qp.md) is an optional lab that compares a quadratic programming solver with IPOPT.

CasADi represents the motion and cost as symbolic expressions. IPOPT solves the resulting constrained problem. SciPy accepts numerical Python functions, while CVXPY uses the structure of a convex problem to pass it to a compatible solver such as OSQP.

---

[Prerequisite · Module 08](../08-mpc-library/index.md) · [Start with the ball optimization](ball-opti.md) · [Next module · Tuning (planned)](../../syllabus.md#10-tuning)
