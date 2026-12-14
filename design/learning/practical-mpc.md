# Practical MPC progression and first experiment

Created 2026-12-13. Revised 2026-12-14. Status: adopted.

The course starts with the prediction step from the [practical roadmap](../../references/PRACTICAL_MPC.md). A Python programmer with PID experience can verify the first motion model by hand before adding a cost or choosing a command.

- Use the [syllabus](../../docs/syllabus.md) as the authority for the 16-module sequence, optional labs and readiness. Keep the core path short by embedding extra applications in related modules.
- Use the [Module 08 controller](../../examples/08-mpc-library/ball-controller/README.md) as a baseline for one CasADi decision. Move to adaptive cruise control for the full feedback exercise so learners transfer their knowledge to a moving target.
- Teach library choices through practical experiments. Pair essential equations with code and measured results. Keep worked solutions available and reserve extended theory for optional reading. Follow the [lesson guidelines](../../AGENTS.md).
- Model only position and velocity, with an acceleration held constant in each sample and no friction. Use the same start for each trial and check all three endpoints.
- Use a movable target line in the Matplotlib window and the same plotting code for a headless export. The marker changes the comparison while the three trajectories use their original commands.
- Keep the alternate [math roadmap](../../references/MPC_ROADMAP.md) as an archival file outside MkDocs.

See the [lesson](../../docs/modules/01-predict-movement/index.md) and [runnable lab](../../examples/01-predict-movement/ball-on-a-line/README.md).
