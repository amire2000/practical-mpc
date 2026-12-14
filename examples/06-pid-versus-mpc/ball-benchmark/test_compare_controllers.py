import pytest

from compare_controllers import (
    ACTIONS,
    DECISIONS,
    DT,
    PUSH_STEP,
    TARGET,
    PositionPID,
    mpc_command,
    run,
    settling_time,
)


def test_pid_freezes_the_integral_when_saturated_in_either_direction():
    pid = PositionPID()
    assert pid(0.0, 0.0) == 2.0
    assert pid(20.0, 0.0) == -2.0
    assert pid.integral == 0.0
    assert pid(9.0, 0.0) == pytest.approx(1.502)
    assert pid.integral == pytest.approx(DT)


def test_settling_requires_both_bands_for_all_remaining_samples():
    states = [(0.0, 0.0), (TARGET, 0.0), (TARGET, 0.2), (TARGET, 0.0)]
    assert settling_time(states) == pytest.approx(3 * DT)
    assert settling_time(states[:-1]) is None


def test_benchmark_uses_the_same_plant_time_window_and_bounds():
    pid_states, pid_commands, pid_times = run(PositionPID())
    mpc_states, mpc_commands, mpc_times = run(mpc_command)
    assert pid_states[0] == mpc_states[0] == (0.0, 0.0)
    assert len(pid_states) == len(mpc_states) == DECISIONS + 1
    assert len(pid_times) == len(mpc_times) == len(pid_commands) == len(mpc_commands) == DECISIONS
    assert all(min(ACTIONS) <= a <= max(ACTIONS) for a in pid_commands)
    assert any(a not in ACTIONS for a in pid_commands)
    assert set(mpc_commands) <= set(ACTIONS)
    assert settling_time(pid_states) == pytest.approx(6.4)
    assert settling_time(mpc_states) == pytest.approx(5.6)


@pytest.mark.parametrize("create_controller", [PositionPID, lambda: mpc_command])
def test_both_controllers_receive_the_same_velocity_jump(create_controller):
    nominal, _, _ = run(create_controller())
    pushed, _, _ = run(create_controller(), 2.0)
    assert nominal[:PUSH_STEP] == pushed[:PUSH_STEP]
    assert pushed[PUSH_STEP][0] == pytest.approx(nominal[PUSH_STEP][0])
    assert pushed[PUSH_STEP][1] - nominal[PUSH_STEP][1] == pytest.approx(2.0)
