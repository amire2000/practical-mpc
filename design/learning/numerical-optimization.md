# Numerical optimization labs

Created 2026-12-14. Status: implemented and verified.

Open up the optimizer built by do-mpc, then reuse the same formulate–solve–apply sequence on a simulated following problem.

- Match the ball model, limits and cost from the first Module 08 decision. Compare the five future samples on the same scoring basis.
- Model cruise control on a straight line with a measured lead speed held constant in each prediction. Simulate lead braking independently, apply one input and replan. Use a desired gap as a soft target and report the measured minimum gap.
- Reuse each problem's equations for the optional solver comparison. Include previous acceleration in the cruise objective and time solves after setup and warm-up.

Related work includes the [Module 09 overview](../../docs/modules/09-numerical-optimization/index.md) and [runnable labs](../../examples/09-numerical-optimization/).

```mermaid
flowchart LR
    A[Measure state] --> B[Build prediction from candidate commands]
    B --> C[Minimize cost within limits]
    C --> D[Apply first command]
    D --> A
```
