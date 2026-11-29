"""Shared motion vocabulary for LLM and rule-derived structured labels."""

SPEED_STATES = ("stopping", "walking_slow", "walking_normal", "walking_fast")
SPEED_TRENDS = ("steady", "accelerating", "decelerating")
DIRECTION_STATES = ("moving_straight", "turning_left", "turning_right")

SPEED_STATE_TO_INDEX = {name: idx for idx, name in enumerate(SPEED_STATES)}
SPEED_TREND_TO_INDEX = {name: idx for idx, name in enumerate(SPEED_TRENDS)}
DIRECTION_STATE_TO_INDEX = {name: idx for idx, name in enumerate(DIRECTION_STATES)}

N_SPEED_STATES = len(SPEED_STATES)
N_SPEED_TRENDS = len(SPEED_TRENDS)
N_DIRECTION_STATES = len(DIRECTION_STATES)
