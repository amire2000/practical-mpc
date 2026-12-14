# Practical MPC progression and first experiment

Created 2026-12-13. Status: adopted.

The course starts with the prediction step from the [practical roadmap](../../references/PRACTICAL_MPC.md). A Python programmer with PID experience can verify the first motion model by hand before adding a cost or choosing a command.

- Keep the full 15-module path in the [syllabus](../../docs/syllabus.md). Link Module 01 directly and describe the remaining work there.
- Model only position and velocity, with an acceleration held constant in each sample and no friction. Use the same start for each trial and check all three endpoints.
- Use a movable target line in the Matplotlib window and the same plotting code for a headless export. The marker changes the comparison while the three trajectories use their original commands.
- Keep the alternate [math roadmap](../../references/MPC_ROADMAP.md) as an archival file outside MkDocs.

See the [lesson](../../docs/modules/01-predict-movement/index.md) and [runnable lab](../../examples/01-predict-movement/ball-on-a-line/README.md).
