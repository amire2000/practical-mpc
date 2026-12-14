# A ball controller with do-mpc

Created 2026-12-14. Status: adopted.

[Module 08](../../docs/modules/08-mpc-library/index.md) uses [a runnable lab](../../examples/08-mpc-library/ball-controller/README.md) to translate the existing ball into a library controller.

- Use do-mpc with CasADi and IPOPT. Keep the exact discrete ball dynamics, five-step horizon and Module 05 tracking cost.
- Bound signed velocity through the terminal sample and bound every acceleration. Stop the run on solver failure.
- Overlay the original Module 05 run with zero push. Both controllers start at rest. The original controller uses three commands and has no speed cap.

```mermaid
flowchart LR
    State[Measured ball state] --> MPC[do-mpc solves the horizon]
    MPC --> Command[Apply first acceleration]
    Command --> Plant[Advance ball one sample]
    Plant --> State
```
