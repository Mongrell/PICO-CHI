"""The pet: its stats, life stages, care and handling.

Follows docs/rules.md. No hardware code in here, so it runs on a PC too.

The pet never reads a clock. The main loop tells it how much time has passed:

    pet = Pet()
    pet.tap()             # the vibration sensor felt a knock
    pet.update(50)        # 50 milliseconds have passed
    pet.feed_meal()       # returns False if the pet refuses
"""
import config

EGG = "egg"
BABY = "baby"
CHILD = "child"
ADULT = "adult"
DEAD = "dead"

CALM = "calm"
NORMAL = "normal"
WILD = "wild"


_SAVED = (
    "stage", "form", "asleep", "sick", "mess", "egg_taps", "gentle", "rough",
    "age_s", "_awake_s", "_starving_s", "_dirty_s", "_doses",
)


def choose_adult(gentle, rough):
    """Pick the adult form from how the pet was handled while growing up."""
    total = gentle + rough
    if total < config.MIN_HANDLING_EVENTS:
        return NORMAL
    # Whole numbers only, so exactly 70% and 30% never suffer from rounding.
    if gentle * 100 >= config.CALM_GENTLE_PERCENT * total:
        return CALM
    if gentle * 100 <= config.WILD_GENTLE_PERCENT * total:
        return WILD
    return NORMAL


class Pet:
    def __init__(self):
        self.stage = EGG
        self.form = None  # calm, normal or wild, once adult
        self.stats = dict(config.START_STATS)

        self.asleep = False
        self.sick = False
        self.mess = 0

        self.egg_taps = 0
        self.gentle = 0
        self.rough = 0

        # Game time, in whole seconds so it never drifts.
        self.age_s = 0
        self._awake_s = 0  # since the last mess
        self._starving_s = 0
        self._dirty_s = 0
        self._doses = 0
        self._spare_ms = 0  # time not yet turned into a full game second

        # Countdowns for reactions, in real milliseconds.
        self._tap_wait = 0
        self._shake_wait = 0
        self._dizzy_ms = 0
        self._scared_ms = 0

    # ---------- What the screen needs to know ----------

    @property
    def alive(self):
        """True from hatching until death. An egg is not alive yet."""
        return self.stage not in (EGG, DEAD)

    @property
    def dizzy(self):
        return self._dizzy_ms > 0

    @property
    def scared(self):
        """True while a shaken egg ignores taps."""
        return self._scared_ms > 0

    @property
    def needs_attention(self):
        """True when the alert icon and the LED should blink."""
        if not self.alive:
            return False
        if self.sick or self.mess:
            return True
        return min(self.stats.values()) < config.ALERT_BELOW

    # ---------- Saving ----------

    def to_dict(self):
        """Everything worth keeping, ready for JSON. Reactions are left out."""
        data = {name: getattr(self, name) for name in _SAVED}
        data["stats"] = dict(self.stats)
        return data

    @classmethod
    def from_dict(cls, data):
        """Rebuild a saved pet. Raises an error if the data makes no sense."""
        pet = cls()
        for name in _SAVED:
            value = data[name]
            if name in ("asleep", "sick"):
                value = bool(value)
            elif name not in ("stage", "form"):
                value = int(value)
                if value < 0:
                    raise ValueError(name)
            setattr(pet, name, value)
        if pet.stage not in (EGG, BABY, CHILD, ADULT, DEAD):
            raise ValueError("stage")
        if pet.form not in (None, CALM, NORMAL, WILD):
            raise ValueError("form")
        if pet.stage == ADULT and pet.form is None:
            raise ValueError("form")
        for name in pet.stats:
            pet.stats[name] = max(0, min(100, float(data["stats"][name])))
        pet.mess = min(config.MAX_MESS, pet.mess)
        return pet

    # ---------- Time ----------

    def update(self, ms, speed=config.NORMAL_SPEED):
        """Move time on by `ms` real milliseconds.

        `speed` makes the pet live faster, for testing. Reactions such as being
        dizzy keep their real length, so they can still be seen.
        """
        self._tap_wait = max(0, self._tap_wait - ms)
        self._shake_wait = max(0, self._shake_wait - ms)
        self._dizzy_ms = max(0, self._dizzy_ms - ms)
        self._scared_ms = max(0, self._scared_ms - ms)

        if not self.alive:
            return
        self._spare_ms += ms * speed
        while self._spare_ms >= 1000 and self.alive:
            self._spare_ms -= 1000
            self._live_one_second()

    def _live_one_second(self):
        # The order matters. It is set out in docs/rules.md.
        self._grow()
        self._use_up_stats()
        self._make_mess()
        self._catch_sickness()
        self._change_health()
        self._sleep_or_wake()

    def _grow(self):
        self.age_s += 1
        baby_ends = config.BABY_MINUTES * 60
        child_ends = baby_ends + config.CHILD_MINUTES * 60
        if self.stage == BABY and self.age_s >= baby_ends:
            self.stage = CHILD
        elif self.stage == CHILD and self.age_s >= child_ends:
            self.stage = ADULT
            self.form = choose_adult(self.gentle, self.rough)

    def _use_up_stats(self):
        loss = config.LOSS_PER_MIN
        rate = config.STAGE_LOSS[self.stage]

        if self.asleep:
            self._add("energy", config.SLEEP_ENERGY_PER_MIN / 60)
            rate *= config.ASLEEP_LOSS
        else:
            self._add("energy", -loss["energy"] * rate / 60)

        happiness = loss["happiness"] * rate
        if self.sick:
            happiness *= config.SICK_HAPPINESS_LOSS
        if self.form == CALM:
            happiness *= config.CALM_HAPPINESS_LOSS
        hygiene = (loss["hygiene"] + self.mess * config.MESS_HYGIENE_LOSS) * rate

        self._add("fullness", -loss["fullness"] * rate / 60)
        self._add("happiness", -happiness / 60)
        self._add("hygiene", -hygiene / 60)

    def _make_mess(self):
        if self.asleep:
            return
        self._awake_s += 1
        if self._awake_s >= config.MESS_EVERY_MINUTES * 60:
            self._awake_s = 0
            self.mess = min(config.MAX_MESS, self.mess + 1)

    def _catch_sickness(self):
        if self.sick:
            return
        starving = self.stats["fullness"] <= 0
        dirty = self.stats["hygiene"] < config.SICK_HYGIENE_BELOW
        self._starving_s = self._starving_s + 1 if starving else 0
        self._dirty_s = self._dirty_s + 1 if dirty else 0
        limit = config.SICK_AFTER_MINUTES * 60
        if self._starving_s >= limit or self._dirty_s >= limit:
            self.sick = True
            self._doses = 0

    def _change_health(self):
        stats = self.stats
        loss = config.SICK_HEALTH_LOSS if self.sick else 0
        for name in ("fullness", "happiness", "hygiene"):
            if stats[name] <= 0:
                loss += config.EMPTY_STAT_HEALTH_LOSS
        if loss:
            self._add("health", -loss / 60)
        elif all(
            stats[name] >= config.RECOVERY_NEEDS
            for name in ("fullness", "happiness", "energy", "hygiene")
        ):
            self._add("health", config.RECOVERY_PER_MIN / 60)

    def _sleep_or_wake(self):
        if self.asleep and self.stats["energy"] >= 100:
            self.asleep = False
        elif not self.asleep and self.stats["energy"] <= 0:
            self.asleep = True

    def _add(self, name, amount):
        """Change a stat, keeping it between 0 and 100."""
        self.stats[name] = max(0, min(100, self.stats[name] + amount))
        if name == "health" and self.stats["health"] <= 0:
            self.stage = DEAD
            self.asleep = False

    # ---------- Care. Each returns False if the pet refuses. ----------

    def can_play(self):
        """Check this before starting the mini-game."""
        return (
            self.alive
            and not self.asleep
            and not self.sick
            and self.stats["energy"] >= config.PLAY_MIN_ENERGY
        )

    def feed_meal(self):
        if not self.alive or self.asleep:
            return False
        if self.stats["fullness"] >= config.MEAL_REFUSED_AT:
            return False
        self._add("fullness", config.MEAL_FULLNESS)
        return True

    def feed_snack(self):
        if not self.alive or self.asleep or self.sick:
            return False
        self._add("fullness", config.SNACK_FULLNESS)
        self._add("happiness", config.SNACK_HAPPINESS)
        self._add("health", config.SNACK_HEALTH)
        return True

    def play(self, won):
        """Give the result of a finished mini-game."""
        if not self.can_play():
            return False
        self._add(
            "happiness",
            config.PLAY_WIN_HAPPINESS if won else config.PLAY_LOSE_HAPPINESS,
        )
        self._add("energy", config.PLAY_ENERGY)
        return True

    def clean(self):
        if not self.alive:
            return False
        self.mess = 0
        self.stats["hygiene"] = 100
        return True

    def sleep(self):
        if not self.alive or self.asleep:
            return False
        if self.stats["energy"] >= config.SLEEP_REFUSED_AT:
            return False
        self.asleep = True
        return True

    def give_medicine(self):
        if not self.alive or not self.sick:
            return False
        self._doses += 1
        if self._doses >= config.MEDICINE_DOSES:
            self.sick = False
            self._starving_s = 0
            self._dirty_s = 0
            self._add("health", config.MEDICINE_HEALTH)
        return True

    # ---------- Handling. Each returns False if nothing happened. ----------

    def tap(self):
        """A gentle knock, felt by the vibration sensor. Not a button."""
        if self.stage == EGG:
            return self._tap_egg()
        if not self.alive or self._tap_wait:
            return False
        if self.asleep:
            self.asleep = False
            self._add("happiness", config.WAKE_BY_TAP_HAPPINESS)
            self._remember(rough=1)
            return True
        self._add("happiness", config.TAP_HAPPINESS)
        self._remember(gentle=1)
        self._tap_wait = config.TAP_COOLDOWN_MS
        return True

    def shake(self):
        """A hard shake, felt by the vibration sensor."""
        if self.stage == EGG:
            self._scared_ms = config.EGG_SCARED_MS
            return True
        if not self.alive or self._shake_wait:
            return False
        if self.asleep:
            self.asleep = False
            self._add("happiness", config.WAKE_BY_SHAKE_HAPPINESS)
            self._remember(rough=2)
            return True
        if self.form == WILD:
            self._add("happiness", config.WILD_SHAKE_HAPPINESS)
        else:
            self._add("happiness", config.SHAKE_HAPPINESS)
            self._dizzy_ms = config.DIZZY_MS
        self._remember(rough=1)
        self._shake_wait = config.SHAKE_COOLDOWN_MS
        return True

    def _tap_egg(self):
        if self.scared:
            return False
        self.egg_taps += 1
        if self.egg_taps >= config.HATCH_TAPS:
            self.stage = BABY
        return True

    def _remember(self, gentle=0, rough=0):
        """Handling only shapes the pet while it is growing up."""
        if self.stage in (BABY, CHILD):
            self.gentle += gentle
            self.rough += rough
