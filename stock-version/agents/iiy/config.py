"""Every business number lives here. Change these, not the code."""
import os

MODEL = os.environ.get("IIY_MODEL", "claude-opus-5-6")
MODEL_PRICE = (4.00, 20.00, 0.20, 5.00)  # $ per 1M tokens: input, output, cache read, cache write

# name: (price per 4 weeks, human coach hours per 4 weeks, description)
PLANS = {
    "listed": (39.0, 0.0, "Daily AI coaching, your own share price and market report. A person reviews safety flags."),
    "coached": (149.0, 1.0, "Everything in Listed, plus a human coach reviewing your plan and one live call every 4 weeks."),
}
SECTORS = {
    "LEAN": "Weight loss", "MASS": "Bodybuilding", "IRON": "Strength",
    "FLOW": "Yoga and mobility", "PACE": "Running and cardio", "LIFE": "General health",
}

# Share price: percent moves. Body weight is deliberately not an input.
START_PRICE = 100.0
MOVE_WORKOUT, MOVE_CHECKIN, MOVE_BEST = 0.6, 0.1, 0.4
MOVE_WEEK_HIT, MOVE_MISSED = 0.6, -0.6
EXTRA_WORKOUTS_COUNTED = 1   # beyond the weekly plan; more earns nothing, so overtraining never pays
MIN_WORKOUT_MINUTES = 10

# Dividends
TERM_DAYS, DIVIDEND_CASH, DIVIDEND_CREDIT = 84, 0.10, 0.15
ATTENDANCE_NEEDED = 11 / 12  # 22 of 24

# Costs (estimates until real bills arrive)
CARD_PERCENT, CARD_FIXED = 0.029, 0.30
COACH_HOURLY = 55.0
FIXED_COSTS_PER_4_WEEKS = 60.0  # hosting, email, tools

# Limits enforced in code
MIN_SECTOR_FOR_PUBLIC_DATA = 5
MAX_NUDGES_PER_WEEK = 2
MAX_PAUSE_DAYS = 14
MAX_TOOL_TURNS = 8
MAX_MESSAGES_PER_DAY = 40
MAX_AI_COST_PER_DAY = 25.0  # dollars, everyone together; past this, messages wait for a person
MAX_AI_COST_PER_CLIENT_PER_DAY = 0.50  # dollars; one heavy chatter can't eat the membership fee
