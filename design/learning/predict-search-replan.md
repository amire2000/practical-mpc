# Prediction horizon, sequence search and feedback

Created 2026-12-14. Status: adopted.

- [Module 03](../../docs/modules/03-prediction-horizon/index.md) compares the same coasting command over 5, 10 and 20 samples. Use the same axes and a marker at 6 m so the longer window is the only one that shows the crossing.
- [Module 04](../../docs/modules/04-brute-force-mpc/index.md) starts at rest with the practical roadmap's 10 m target. Enumerate all 243 five-command sequences and reuse the squared position and speed cost from Module 02. Break exact ties by enumeration order.
- [Module 05](../../docs/modules/05-receding-horizon/index.md) repeats that same search for 50 decisions. Apply only the first command, then advance the plant. A one-time velocity jump happens immediately before a measurement, leaving position continuous. Compare the previous prediction and the revised one on a shared time axis. Animate the executed path and active forecast, and export a static comparison for headless runs.
- Preserve the first two labs' entry points and share their existing model and cost across the new labs. Keep PID benchmarking for Module 06.
