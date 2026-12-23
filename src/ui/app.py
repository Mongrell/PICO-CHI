"""The game: joins the pet, the screens, saving and time together.

It knows nothing about real hardware. src/main.py runs it on the Pico and
tools/preview.py runs it in a window on a PC. Both do the same three things:

    app.update(ms, events)    # events: "a", "b", "c", "tap", "shake"
    if app.needs_draw():
        app.draw(screen)
"""
import config
from game.pet import DEAD, EGG, Pet
from ui import screens


class App:
    def __init__(self, store, speed=config.NORMAL_SPEED):
        self.store = store
        self.speed = speed
        self.pet = store.load() or Pet()
        self.screen = screens.Start()
        self.frame = 0
        self.screen_on = True

        self._stage = self.pet.stage
        self._dirty = True
        self._frame_ms = 0
        self._draw_ms = 0
        self._idle_ms = 0
        self._save_in = config.SAVE_EVERY_MS

    # ---------- Called by the main loop ----------

    def update(self, ms, events=()):
        events = self._wake_screen(ms, events)
        for event in events:
            self.screen.handle(self, event)
            self.redraw()
        self.screen.update(self, ms)

        # The pet waits until the player has pressed B on the start screen.
        if self.screen.pet_lives:
            self.pet.update(ms, self.speed)
            self._notice_changes()
            self._save_in -= ms
            if self._save_in <= 0:
                self.save_now()

        self._draw_ms += ms
        self._frame_ms += ms
        if self._frame_ms >= config.FRAME_MS:
            self._frame_ms %= config.FRAME_MS
            self.frame ^= 1
            self.redraw()

    def needs_draw(self):
        return self.screen_on and self._dirty and self._draw_ms >= config.DRAW_EVERY_MS

    def draw(self, screen):
        screen.fill(0)
        self.screen.draw(self, screen)
        self._dirty = False
        self._draw_ms = 0

    @property
    def led_on(self):
        """Blinks when the pet needs something, even if the screen is off."""
        return self.screen.pet_lives and self.pet.needs_attention and self.frame == 1

    # ---------- Called by the screens ----------

    def go(self, screen):
        self.screen = screen
        self.redraw()

    def redraw(self):
        self._dirty = True

    def save_soon(self):
        self._save_in = min(self._save_in, config.SAVE_AFTER_ACTION_MS)

    def save_now(self):
        self.store.save(self.pet)
        self._save_in = config.SAVE_EVERY_MS

    def play(self):
        """Go to the right screen for the pet we have."""
        self._stage = self.pet.stage
        if self.pet.stage == EGG:
            self.go(screens.Hatch())
        elif self.pet.stage == DEAD:
            self.go(screens.GameOver())
        else:
            self.go(screens.Home())

    def new_egg(self):
        self.pet = Pet()
        self.save_now()
        self.play()

    # ---------- Inside ----------

    def _wake_screen(self, ms, events):
        """Turn the screen off when idle. The press that wakes it does nothing else."""
        if not events:
            self._idle_ms += ms
            if self._idle_ms >= config.SCREEN_OFF_MS:
                self.screen_on = False
            return events
        self._idle_ms = 0
        if self.screen_on:
            return events
        self.screen_on = True
        self.redraw()
        return ()

    def _notice_changes(self):
        stage = self.pet.stage
        if stage == self._stage:
            return
        if stage == DEAD:
            self.go(screens.GameOver())
        elif self.screen.busy:
            return  # announce it when the mini-game is over
        else:
            self.go(screens.GrowUp())
        self._stage = stage
        self.save_now()
