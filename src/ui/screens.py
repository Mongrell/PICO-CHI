"""Every screen in the game. Pictures: docs/images/PICO-CHI_screens.png.

A screen has three jobs:
    handle(app, event)   react to "a", "b", "c", "tap" or "shake"
    update(app, ms)      move its own timers on
    draw(app, screen)    draw itself on an empty screen
"""
import config
from game.pet import ADULT
from game.still import LOST, PLAYING, WON, StillGame
from ui import draw

WIDTH = 128
FLOOR = 63
HEADER_Y = 4  # text in the yellow band

MENU = ("icon_feed", "icon_play", "icon_clean", "icon_sleep", "icon_med", "icon_status")


# ---------- Drawing shared by several screens ----------


def centre(screen, text, y):
    screen.text(text, (WIDTH - 8 * len(text)) // 2, y)


def ground(screen):
    screen.hline(0, FLOOR, WIDTH, 1)
    for x in range(5, WIDTH, 17):
        screen.pixel(x, FLOOR - 1, 1)
        screen.pixel(x + 1, FLOOR - 2, 1)
        screen.pixel(x + 2, FLOOR - 1, 1)


def snore(screen, x, y):
    for dx, dy, size in ((0, 10, 3), (6, 5, 4), (13, 0, 5)):
        left, top = x + dx, y + dy
        screen.hline(left, top, size + 1, 1)
        screen.line(left + size, top, left, top + size, 1)
        screen.hline(left, top + size, size + 1, 1)


def looks(pet):
    """The first half of the pet's sprite names: baby, child, calm..."""
    return pet.form if pet.stage == ADULT else pet.stage


def pet_sprite(pet, happy=False, sad=False):
    if pet.asleep:
        mood = "asleep"
    elif pet.dizzy:
        mood = "dizzy"
    elif pet.sick:
        mood = "sick"
    elif happy:
        mood = "happy"
    elif sad or pet.needs_attention:
        mood = "sad"
    else:
        mood = "idle"
    return looks(pet) + "_" + mood


class Screen:
    pet_lives = True  # does time pass for the pet on this screen?
    busy = False  # should news such as growing up wait?

    def handle(self, app, event):
        pass

    def update(self, app, ms):
        pass

    def draw(self, app, screen):
        pass


# ---------- Before the game ----------


class Start(Screen):
    pet_lives = False

    def handle(self, app, event):
        if event == "b":
            app.play()

    def draw(self, app, screen):
        centre(screen, "PICO-CHI", HEADER_Y)
        if app.pet.alive:
            draw.pet(screen, looks(app.pet) + "_idle", app.frame, floor_y=52)
        else:
            draw.sprite(screen, "egg", 52, 20)
        centre(screen, "PRESS B", 55)


class Hatch(Screen):
    """Knock on the board or desk until the egg opens."""

    def __init__(self):
        self.wobble_ms = 0

    def handle(self, app, event):
        if event == "tap":
            if app.pet.tap():
                self.wobble_ms = 300
                app.save_soon()
        elif event == "shake":
            app.pet.shake()

    def update(self, app, ms):
        if self.wobble_ms:
            self.wobble_ms = max(0, self.wobble_ms - ms)
            app.redraw()

    def draw(self, app, screen):
        pet = app.pet
        centre(screen, "TOO ROUGH!" if pet.scared else "KNOCK KNOCK!", HEADER_Y)
        taps = pet.egg_taps
        cracks = 2 if taps >= 6 else 1 if taps >= 3 else 0
        x = 52
        if self.wobble_ms:
            x += 2 if (self.wobble_ms // 100) % 2 else -2
            for x1, y1, x2, y2 in (
                (44, 30, 40, 27), (42, 38, 37, 38), (44, 46, 40, 49),
                (83, 30, 87, 27), (85, 38, 90, 38), (83, 46, 87, 49),
            ):
                screen.line(x1, y1, x2, y2, 1)
        draw.sprite(screen, "egg", x, 33, cracks)
        ground(screen)


# ---------- The main screen ----------


class Home(Screen):
    """The pet, with the care menu in the yellow band."""

    def __init__(self, reaction=None):
        self.selected = None
        self.reaction = None
        self.left_ms = 0
        if reaction:
            self.react(reaction)

    def react(self, name, ms=1500):
        """Show a short animation: meal, snack, clean, med, heart, grumpy or no."""
        self.reaction = name
        self.left_ms = ms

    def handle(self, app, event):
        if event == "a":
            self.selected = 0 if self.selected is None else (self.selected + 1) % len(MENU)
        elif event == "c":
            self.selected = None
        elif event == "b":
            if self.selected is not None:
                self._choose(app, MENU[self.selected])
        elif event in ("tap", "shake"):
            self._touch(app, event)

    def _choose(self, app, item):
        pet = app.pet
        if item == "icon_status":
            app.go(Status())
        elif item == "icon_clean":
            pet.clean()
            self._done(app, "clean")
        elif item == "icon_med":
            self._done(app, "med" if pet.give_medicine() else "no")
        elif item == "icon_sleep":
            if pet.sleep():
                app.save_soon()
            else:
                self.react("no")
        elif pet.asleep:
            self.react("no")
        elif item == "icon_feed":
            app.go(Feed())
        elif pet.can_play():
            app.go(Still())
        else:
            self.react("no")

    def _done(self, app, reaction):
        self.react(reaction)
        app.save_soon()

    def _touch(self, app, event):
        pet = app.pet
        was_asleep = pet.asleep
        if not (pet.tap() if event == "tap" else pet.shake()):
            return
        app.save_soon()
        if was_asleep:
            self.react("grumpy")
        elif not pet.dizzy:
            self.react("heart")

    def update(self, app, ms):
        if self.reaction:
            self.left_ms -= ms
            if self.left_ms <= 0:
                self.reaction = None
            app.redraw()

    def draw(self, app, screen):
        pet = app.pet
        doing = self.reaction
        for slot, name in enumerate(MENU):
            draw.icon(screen, name, slot, selected=slot == self.selected)
        if pet.needs_attention and app.frame:
            draw.sprite(screen, "icon_alert", 115, 3)

        x = 56 if pet.mess else 64
        if doing == "no" and not pet.asleep:
            x += 3 if (self.left_ms // 120) % 2 else -3  # shake its head
        name = pet_sprite(
            pet,
            happy=doing in ("meal", "snack", "heart"),
            sad=doing in ("no", "grumpy"),
        )
        draw.pet(screen, name, app.frame, centre_x=x)
        half = draw.size(name)[0] // 2
        self._draw_extras(app, screen, x - half, x + half)

        for mess_x in (92, 110, 8)[: pet.mess]:
            draw.sprite(screen, "mess", mess_x, 53)
        ground(screen)

    def _draw_extras(self, app, screen, left, right):
        """Hearts, stars, food and so on, beside the pet."""
        doing = self.reaction
        if doing in ("meal", "snack"):
            draw.sprite(screen, doing, max(0, left - 16), 48)
        elif doing == "med":
            draw.sprite(screen, "icon_med", left - 14, 50)
        elif doing == "clean":
            x = self.left_ms * 118 // 1500
            screen.fill_rect(x - 2, 50, 14, 13, 0)  # so it shows in front of the pet
            draw.sprite(screen, "icon_clean", x, 52)
        elif doing == "heart":
            draw.sprite(screen, "heart", left - 10, 28)
            draw.sprite(screen, "heart", right + 3, 20 + app.frame * 2)
            draw.sprite(screen, "heart", right + 8, 34)
        elif app.pet.asleep:
            snore(screen, right + 4, 22 + app.frame * 2)
        elif app.pet.dizzy:
            draw.sprite(screen, "star", left - 10, 22 + app.frame * 3)
            draw.sprite(screen, "star", right + 3, 20)
            draw.sprite(screen, "star", right + 8, 34 - app.frame * 3)


# ---------- Screens opened from the menu ----------


class Feed(Screen):
    CHOICES = (("MEAL", "meal"), ("SNACK", "snack"))

    def __init__(self):
        self.selected = 0

    def handle(self, app, event):
        if event == "a":
            self.selected ^= 1
        elif event == "c":
            app.go(Home())
        elif event == "b":
            pet = app.pet
            eaten = pet.feed_snack() if self.selected else pet.feed_meal()
            if eaten:
                app.save_soon()
            app.go(Home(self.CHOICES[self.selected][1] if eaten else "no"))

    def draw(self, app, screen):
        for slot, name in enumerate(MENU):
            draw.icon(screen, name, slot, selected=slot == 0)
        for row, (label, picture) in enumerate(self.CHOICES):
            y = 25 + row * 18
            screen.text(label, 46, y)
            draw.sprite(screen, picture, 94, y - 1)
            if row == self.selected:
                for i in range(4):
                    screen.vline(34 + i, y + i, 8 - 2 * i, 1)


class Status(Screen):
    ROWS = (
        ("FOOD", "fullness"), ("JOY", "happiness"), ("REST", "energy"),
        ("WASH", "hygiene"), ("HP", "health"),
    )

    def handle(self, app, event):
        if event in ("b", "c"):
            app.go(Home())

    def draw(self, app, screen):
        pet = app.pet
        minutes = pet.age_s // 60
        centre(screen, f"{looks(pet).upper()} {minutes // 60}H{minutes % 60:02d}", HEADER_Y)
        for row, (label, stat) in enumerate(self.ROWS):
            y = 17 + row * 19 // 2
            screen.text(label, 2, y)
            screen.rect(40, y, 86, 7, 1)
            screen.fill_rect(42, y + 2, int(pet.stats[stat] * 82 / 100), 3, 1)


class Still(Screen):
    """Don't Wake the Baby. Any movement, even a button press, loses."""

    busy = True
    TEASES = ("", "LOOK UP!", "", "PRESS A!", "")
    RESULT_MS = 2000

    def __init__(self):
        self.game = StillGame()
        self.result_ms = 0

    def handle(self, app, event):
        self.game.moved()

    def update(self, app, ms):
        if self.result_ms:
            self.result_ms -= ms
            if self.result_ms <= 0:
                app.go(Home("heart" if self.game.state == WON else None))
            return
        second = self.game.seconds_left
        self.game.update(ms)
        if self.game.state != PLAYING:
            app.pet.play(self.game.state == WON)
            app.save_soon()
            self.result_ms = self.RESULT_MS
            app.redraw()
        elif self.game.seconds_left != second:
            app.redraw()

    def draw(self, app, screen):
        game = self.game
        if game.state == PLAYING:
            centre(screen, f"SHHH... {game.seconds_left}", HEADER_Y)
            screen.rect(8, 20, 112, 5, 1)
            left = config.STILL_GAME_MS - game.elapsed_ms
            screen.fill_rect(10, 22, 108 * left // config.STILL_GAME_MS, 1, 1)
            tease = self.TEASES[game.elapsed_ms // 2000 % len(self.TEASES)]
            if tease:
                centre(screen, tease, 30 + app.frame * 2)
            else:
                snore(screen, 76, 30)
            draw.pet(screen, "baby_asleep", app.frame)
        elif game.state == LOST:
            centre(screen, "IT WOKE UP!", HEADER_Y)
            draw.pet(screen, "baby_sad", app.frame)
        else:
            centre(screen, "YOU WIN!", HEADER_Y)
            draw.pet(screen, "baby_happy", app.frame)
            draw.sprite(screen, "star", 38, 30)
            draw.sprite(screen, "star", 84, 30)
        ground(screen)


# ---------- Big moments ----------


class Moment(Screen):
    """Stays until a button is pressed, but ignores the first second."""

    def __init__(self):
        self.shown_ms = 0

    def update(self, app, ms):
        self.shown_ms += ms

    def handle(self, app, event):
        if event in ("a", "b", "c") and self.shown_ms >= 1000:
            self.close(app)


class GrowUp(Moment):
    def close(self, app):
        app.go(Home())

    def draw(self, app, screen):
        pet = app.pet
        name = looks(pet).upper()
        centre(screen, f"{name} ADULT!" if pet.form else f"IT'S A {name}!", HEADER_Y)
        draw.pet(screen, looks(pet) + "_idle", app.frame)
        for x, y in ((22, 24), (34, 42), (92, 42), (102, 24)):
            draw.sprite(screen, "star", x, y + app.frame * 2)
        ground(screen)


class GameOver(Moment):
    def handle(self, app, event):
        if event == "b":
            super().handle(app, event)

    def close(self, app):
        app.new_egg()

    def draw(self, app, screen):
        centre(screen, "GOODBYE", HEADER_Y)
        draw.sprite(screen, "ghost", 50, 19 + app.frame)
        centre(screen, "B: NEW EGG", 54)
