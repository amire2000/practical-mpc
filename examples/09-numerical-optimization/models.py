"""Shared prediction equations for the Module 09 solver comparisons."""

BALL_DT = 0.2
BALL_STEPS = 5
TARGET = 10.0
SPEED_WEIGHT = 0.5
BALL_ACCEL = 2.0
BALL_SPEED = 2.0

CAR_DT = 0.25
CAR_STEPS = 12
BRAKE = -4.0
THROTTLE = 2.0
HEADWAY = 1.2
STANDSTILL = 5.0


# --8<-- [start:ball]
def ball_prediction(commands):
    """Predict future positions and speeds from rest."""
    position = speed = 0.0
    positions, speeds = [], []
    for command in commands:
        position += BALL_DT * speed + 0.5 * BALL_DT**2 * command
        speed += BALL_DT * command
        positions.append(position)
        speeds.append(speed)
    return positions, speeds


def ball_cost(positions, speeds):
    """Score the five future states using the Module 08 weights."""
    return sum((p - TARGET)**2 + SPEED_WEIGHT * v**2 for p, v in zip(positions, speeds))
# --8<-- [end:ball]


# --8<-- [start:cruise]
def cruise_prediction(commands, gap, speed, lead_speed):
    """Predict future bumper gaps and ego speeds at constant lead speed."""
    gaps, speeds = [], []
    for command in commands:
        gap += CAR_DT * (lead_speed - speed) - 0.5 * CAR_DT**2 * command
        speed += CAR_DT * command
        gaps.append(gap)
        speeds.append(speed)
    return gaps, speeds
# --8<-- [end:cruise]


def cruise_cost(commands, gaps, speeds, previous, weight, square):
    """Penalize gap error, acceleration and changes in acceleration."""
    cost = 0.0
    for command, gap, speed in zip(commands, gaps, speeds):
        cost += (square(gap - STANDSTILL - HEADWAY * speed)
                 + 0.1 * square(command) + weight * square(command - previous))
        previous = command
    return cost
