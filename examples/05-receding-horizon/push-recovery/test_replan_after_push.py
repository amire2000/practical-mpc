import pytest

from replan_after_push import DECISIONS, PUSH_STEP, run


def test_push_changes_velocity_before_the_next_decision():
    decisions, final_state = run(2.0)
    old_commands, old_samples, _ = decisions[PUSH_STEP - 1]
    new_commands, new_samples, _ = decisions[PUSH_STEP]
    assert len(decisions) == DECISIONS
    assert new_samples[0][1] == pytest.approx(old_samples[1][1])
    assert new_samples[0][2] - old_samples[1][2] == pytest.approx(2.0)
    assert old_commands[1] == 2.0
    assert new_commands[0] == -2.0
    assert decisions[PUSH_STEP + 1][1][0][1:] == pytest.approx(new_samples[1][1:])
    assert final_state == pytest.approx((9.88, 0.0))


def test_no_push_matches_the_reference_run():
    _, final_state = run(0.0)
    assert final_state == pytest.approx((9.92, 0.0))
