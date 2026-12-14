# Speed limits in the ball MPC search

Created 2026-12-14. Status: adopted.

[Module 07](../../docs/modules/07-constraints/index.md) adds a hard speed constraint to the existing five-command search. The [lab](../../examples/07-constraints/speed-limit/README.md) starts the ball at 0 m and 1.6 m/s with a target at 10 m. The existing action set bounds acceleration to ±2 m/s².

- Classify plans by the magnitude of velocity at each sample, including the current state. Velocity is linear within each constant-acceleration step, so checking both ends also covers the intervening interval. Use a small floating-point tolerance at the boundary.
- Choose the lowest-cost feasible plan and apply its first command. Plot feasible and rejected predictions and mark the chosen path.
- If every plan is rejected, report infeasibility and apply the allowed command that minimizes the next sample's speed magnitude. Break ties by choosing the smaller acceleration magnitude. Record that one recovery step separately and compare it with the requested limit.
