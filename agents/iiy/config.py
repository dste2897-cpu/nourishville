"""Every business number lives here. Change these, not the code."""
import os

MODEL = os.environ.get("IIY_MODEL", "claude-opus-5-6")
MODEL_PRICE = (4.00, 20.00, 0.20, 5.00)  # $ per 1M tokens: input, output, cache read, cache write

# name: (price per 4 weeks, human coach hours per 4 weeks, description)
PLANS = {
    "listed": (39.0, 0.0, "The whole town, a daily AI coach and a weekly report. A person reviews safety flags."),
    "coached": (149.0, 1.0, "Everything in Town, plus a human coach reviewing your plan and one live call every 4 weeks."),
}
SECTORS = {
    "LEAN": "Weight loss", "MASS": "Bodybuilding", "IRON": "Strength",
    "FLOW": "Yoga and mobility", "PACE": "Running and cardio", "LIFE": "General health",
}

PLAN_NAMES = {"listed": "Town", "coached": "Coached"}

# The town. Coins come from moving, resting and small habits, are never sold, and have no cash value.
ROOMS = {"gym": "Iron Kettle Gym", "yoga": "Maple Yoga", "dance": "Two Step Dance Hall", "lake": "Lakeside Path"}
SESSION_LENGTHS = (10, 20, 30, 45)
COIN_MINUTES_PER_DAY = 60    # one coin a minute, then none, so overdoing it never pays
REST_COINS, REST_DAYS_PER_WEEK = 20, 2
HABITS, HABIT_COINS = ("water", "veg", "meal"), 5
LONGEST_BREAK_MINUTES = 60   # a paused session ends by itself after this
POOL_MINUTES = 1500          # everyone's minutes together build the pool
SHOP = {"tee": ("shirt", 20), "mint": ("shirt", 20), "berry": ("shirt", 35), "navy": ("shirt", 35), "band": ("hat", 15), "cap": ("hat", 30), "straw": ("hat", 45),
        "specs": ("extra", 25), "flower": ("extra", 15), "plant": ("home", 25), "lamp": ("home", 30), "rug": ("home", 30), "dog": ("home", 90)}
LOOKS = {"hair": ("short", "bob", "bun", "tail", "puff"), "hc": ("#1f1613", "#4a2c1c", "#a0562b", "#d8b06a", "#9a9aa4", "#c2557e"), "skin": ("#f6d3b5", "#e2ab80", "#c98d60", "#96603d", "#5e3a26")}
FIRST_LOOK = {"hair": "bob", "hc": "#4a2c1c", "skin": "#e2ab80", "shirt": None, "hat": None, "extra": None}

# Share price, from the earlier stock idea. Still worked out each night, but shown to nobody. Percent moves. Body weight is deliberately not an input.
START_PRICE = 100.0
MOVE_WORKOUT, MOVE_CHECKIN, MOVE_BEST = 0.6, 0.1, 0.4
MOVE_WEEK_HIT, MOVE_MISSED = 0.6, -0.6
EXTRA_WORKOUTS_COUNTED = 1   # beyond the weekly plan; more earns nothing, so overtraining never pays
MIN_WORKOUT_MINUTES = 10

# Show-up reward ("dividend" in the code)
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
MAX_MESSAGES_PER_DAY = 40    # answered by an agent
MESSAGES_PER_MINUTE, MESSAGES_KEPT_PER_DAY = 10, 200  # past these, the message is refused
REPLY_SECONDS, JOB_SECONDS = 75, 600  # the longest an agent may take altogether
MAX_AI_COST_PER_DAY = 25.0  # dollars, all members' chats together; past this, messages wait for a person
MAX_AI_COST_LEADS_PER_DAY = 5.0  # dollars, everyone who hasn't joined yet. Kept apart so strangers can't switch the Coach off for members
MAX_AI_COST_JOBS_PER_DAY = 10.0  # dollars, the nightly work and the owner's brief
MAX_AI_COST_PER_CLIENT_PER_DAY = 0.50  # dollars; one heavy chatter can't eat the membership fee
