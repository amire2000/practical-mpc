import pytest

from constrain_speed import (
    ACTIONS,
    DEFAULT_SPEED_LIMIT,
    DT,
    START_VELOCITY,
    choose_action,
    classify_candidates,
    simulate,
    within_speed_limit,
)


def test_search_rejects_a_plan_that_exceeds_the_limit_midway():
    feasible, rejected = classify_candidates(0.0, START_VELOCITY, DEFAULT_SPEED_LIMIT)
    assert (len(feasible), len(rejected)) == (171, 72)
    _, samples, _ = next(plan for plan in rejected if plan[0] == (2, 2, -2, -2, 0))
    assert abs(samples[-1][2]) < DEFAULT_SPEED_LIMIT
    assert abs(samples[2][2]) > DEFAULT_SPEED_LIMIT

    action, plan = choose_action(feasible, START_VELOCITY)
    assert all(command in ACTIONS for command in plan[0])
    assert all(within_speed_limit(v, DEFAULT_SPEED_LIMIT) for _, _, v in plan[1])
    assert plan[2] == min(candidate[2] for candidate in feasible)
    assert action == plan[0][0] == 2.0


@pytest.mark.parametrize("direction", [1, -1])
def test_infeasible_search_applies_one_recovery_command(direction):
    velocity = START_VELOCITY * direction
    feasible, rejected = classify_candidates(0.0, velocity, 1.0)
    assert not feasible
    assert len(rejected) == 243
    action, plan = choose_action(feasible, velocity)
    assert plan is None
    assert action == -2.0 * direction
    _, next_velocity = simulate(0.0, velocity, action, DT)
    assert abs(next_velocity) == pytest.approx(1.2)
    assert not within_speed_limit(next_velocity, 1.0)


def test_speed_limit_includes_both_boundaries_and_tolerates_roundoff():
    assert within_speed_limit(2.0, 2.0)
    assert within_speed_limit(-2.0000000000000004, 2.0)
    assert not within_speed_limit(-2.01, 2.0)
