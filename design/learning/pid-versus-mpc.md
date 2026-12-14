# PID and MPC on the same ball

Created 2026-12-14. Status: adopted.

[Module 06](../../docs/modules/06-pid-versus-mpc/index.md) compares feedback rules through a [shared benchmark](../../examples/06-pid-versus-mpc/ball-benchmark/README.md).

- Start both controllers at rest at 0 m with the target at 10 m. Run 50 decisions at 0.2 s per decision, with acceleration bounded to ±2 m/s². An optional push makes the same one-time velocity change before each controller's measurement at 1.6 s.
- Keep Module 05's MPC search and its three discrete actions. Use a continuous-output position PID within the same bounds. Compute its derivative term from negative measured velocity, the exact error rate for a fixed target. Freeze the integral when its update would drive a saturated output further into saturation.
- Compare overshoot and final position error. Count a run as settled when it enters both the ±0.10 m position band and the ±0.10 m/s velocity band and stays inside both through the last sample. Time the controller decisions separately from the plant and plotting, and report the median.
