"""Pins and tuning numbers. The game rules are explained in docs/rules.md.

This file must not import anything, so the game can run on a PC.
"""

# --- Pins (GP numbers) ---
PIN_SDA = 4
PIN_SCL = 5
PIN_BUTTON_A = 11
PIN_BUTTON_B = 12
PIN_BUTTON_C = 13
PIN_VIBRATION = 16

# --- Speed ---
NORMAL_SPEED = 1
DEBUG_SPEED = 60  # 1 real second = 1 game minute

# --- Stats when the egg hatches (0-100, 100 is always good) ---
START_STATS = {
    "fullness": 50,
    "happiness": 50,
    "energy": 80,
    "hygiene": 100,
    "health": 100,
}

# --- Points lost per game minute, for a child who is awake ---
LOSS_PER_MIN = {
    "fullness": 1.0,
    "happiness": 0.8,
    "energy": 0.5,
    "hygiene": 0.3,
}
MESS_HYGIENE_LOSS = 1.0  # extra, for each mess on screen
STAGE_LOSS = {"baby": 1.5, "child": 1.0, "adult": 0.6}
ASLEEP_LOSS = 0.3
SICK_HAPPINESS_LOSS = 2
CALM_HAPPINESS_LOSS = 0.75

# --- Life stages ---
HATCH_TAPS = 8
BABY_MINUTES = 10
CHILD_MINUTES = 60

# --- Sleep ---
SLEEP_ENERGY_PER_MIN = 3
SLEEP_REFUSED_AT = 90

# --- Care ---
MEAL_FULLNESS = 30
MEAL_REFUSED_AT = 90
SNACK_FULLNESS = 10
SNACK_HAPPINESS = 10
SNACK_HEALTH = -2
PLAY_WIN_HAPPINESS = 25
PLAY_LOSE_HAPPINESS = 5
PLAY_ENERGY = -10
PLAY_MIN_ENERGY = 15
MEDICINE_DOSES = 2
MEDICINE_HEALTH = 20

# --- Mess ---
MESS_EVERY_MINUTES = 25
MAX_MESS = 3

# --- Health ---
SICK_AFTER_MINUTES = 10
SICK_HYGIENE_BELOW = 20
SICK_HEALTH_LOSS = 1.0
EMPTY_STAT_HEALTH_LOSS = 0.5
RECOVERY_PER_MIN = 0.2
RECOVERY_NEEDS = 50

# --- Handling: points ---
TAP_HAPPINESS = 3
SHAKE_HAPPINESS = -10
WAKE_BY_TAP_HAPPINESS = -10
WAKE_BY_SHAKE_HAPPINESS = -20
WILD_SHAKE_HAPPINESS = 3

# --- Handling: real milliseconds, not sped up in debug mode ---
TAP_COOLDOWN_MS = 30_000
SHAKE_COOLDOWN_MS = 10_000
DIZZY_MS = 5_000
EGG_SCARED_MS = 10_000

# --- The pet asks for attention when a stat is below this ---
ALERT_BELOW = 25

# --- Mini-game: Don't Wake the Baby ---
STILL_GAME_MS = 10_000
STILL_GAME_GRACE_MS = 1_000  # ignore the button press that started the game

# --- Screen and saving ---
FRAME_MS = 500  # how long each animation frame is shown
DRAW_EVERY_MS = 80  # at most about 12 redraws per second
SCREEN_OFF_MS = 120_000  # blank the screen when nobody is playing
SAVE_FILE = "save.json"
SAVE_EVERY_MS = 300_000
SAVE_AFTER_ACTION_MS = 3_000  # wait a moment, so quick actions share one save

# --- Buttons ---
BUTTON_DEBOUNCE_MS = 20
BUTTON_LONG_MS = 800

# --- Vibration sensor ---
# Measured on 27 December 2026 with src/measure_sensor.py. The sensor rests low.
#   short movements   6 to 22 pulses, 34 to 147 ms
#   long movements    154 and 185 pulses, 1605 and 1826 ms
#   tiny bumps        1 to 3 pulses, up to 29 ms (ignored)
TAP_MIN_PULSES = 4
SHAKE_MIN_PULSES = 40
SHAKE_MIN_MS = 400
SENSOR_QUIET_MS = 150  # this much silence ends a gesture
# Not a guess: from docs/rules.md and CLAUDE.md.
SENSOR_IGNORE_AFTER_BUTTON_MS = 150

# --- Which adult it becomes ---
MIN_HANDLING_EVENTS = 10
CALM_GENTLE_PERCENT = 70
WILD_GENTLE_PERCENT = 30
