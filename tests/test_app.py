"""The whole game, played through its buttons and sensor."""
import config
import framebuf
import pytest
from game.pet import ADULT, BABY, CHILD, DEAD, EGG
from game.save import SaveFile
from helpers import grown_up, hatched, look_after
from ui import screens
from ui.app import App


class MemoryStore:
    """Counts saves instead of writing files."""

    def __init__(self, pet=None):
        self.pet = pet
        self.saves = 0

    def load(self):
        return self.pet

    def save(self, pet):
        self.saves += 1
        return True


def make(pet=None, start=True):
    app = App(MemoryStore(pet))
    if start:
        press(app, "b")
    return app


def wait(app, ms, step=50):
    for _ in range(ms // step):
        app.update(step)


def press(app, *events):
    for event in events:
        app.update(20, [event])


def picture(app):
    screen = framebuf.FrameBuffer(bytearray(1024), 128, 64, framebuf.MONO_HLSB)
    app.draw(screen)
    return screen


def choose(app, name):
    """Pick a menu item with the A button."""
    press(app, "c", *["a"] * (screens.MENU.index(name) + 1), "b")


def test_first_start_leads_to_the_egg():
    app = make(start=False)
    assert isinstance(app.screen, screens.Start)
    press(app, "a", "c", "tap")
    assert isinstance(app.screen, screens.Start)
    press(app, "b")
    assert isinstance(app.screen, screens.Hatch)


def test_knocking_hatches_the_egg_and_shows_the_baby():
    app = make()
    press(app, *["tap"] * 8)
    assert app.pet.stage == BABY
    assert isinstance(app.screen, screens.GrowUp)
    press(app, "tap", "b")  # too soon: this could be one knock too many
    assert isinstance(app.screen, screens.GrowUp)
    wait(app, 1000)
    press(app, "b")
    assert isinstance(app.screen, screens.Home)


def test_the_pet_waits_on_the_start_screen():
    app = make(hatched(), start=False)
    wait(app, 60_000)
    assert app.pet.age_s == 0


def test_a_moves_through_the_menu_and_c_leaves_it():
    app = make(hatched())
    seen = []
    for _ in range(7):
        press(app, "a")
        seen.append(app.screen.selected)
    assert seen == [0, 1, 2, 3, 4, 5, 0]
    press(app, "c")
    assert app.screen.selected is None
    press(app, "b")
    assert isinstance(app.screen, screens.Home)


def test_meal_and_snack():
    app = make(hatched())
    choose(app, "icon_feed")
    press(app, "b")
    assert app.pet.stats["fullness"] == pytest.approx(80, abs=0.1)
    assert app.screen.reaction == "meal"
    choose(app, "icon_feed")
    press(app, "a", "b")
    assert app.pet.stats["fullness"] == pytest.approx(90, abs=0.1)
    assert app.screen.reaction == "snack"
    choose(app, "icon_feed")
    app.pet.stats["fullness"] = 95
    press(app, "b")
    assert app.screen.reaction == "no"


def test_clean_sleep_medicine_and_status():
    app = make(hatched())
    app.pet.mess = 2
    choose(app, "icon_clean")
    assert app.pet.mess == 0
    choose(app, "icon_med")
    assert app.screen.reaction == "no"
    app.pet.sick = True
    choose(app, "icon_med")
    choose(app, "icon_med")
    assert not app.pet.sick
    choose(app, "icon_sleep")
    assert app.pet.asleep
    choose(app, "icon_status")
    assert isinstance(app.screen, screens.Status)
    press(app, "c")
    assert isinstance(app.screen, screens.Home)


def test_a_sleeping_pet_refuses_food_and_play():
    app = make(hatched())
    app.pet.sleep()
    for item in ("icon_feed", "icon_play"):
        choose(app, item)
        assert isinstance(app.screen, screens.Home)
        assert app.screen.reaction == "no"


def test_holding_still_wins():
    app = make(hatched())
    before = app.pet.stats["happiness"]
    choose(app, "icon_play")
    assert isinstance(app.screen, screens.Still)
    press(app, "b")  # still within the first second
    wait(app, 10_000)
    assert app.pet.stats["happiness"] == pytest.approx(before + 25, abs=0.5)
    wait(app, 2_000)
    assert isinstance(app.screen, screens.Home)


@pytest.mark.parametrize("event", ["tap", "shake", "a", "b", "c"])
def test_any_movement_loses(event):
    app = make(hatched())
    before = app.pet.stats["happiness"]
    choose(app, "icon_play")
    wait(app, 3_000)
    press(app, event)
    app.update(50)
    assert app.pet.stats["happiness"] == pytest.approx(before + 5, abs=0.5)
    assert app.pet.gentle == app.pet.rough == 0


def test_growing_up_waits_for_the_mini_game():
    app = make(hatched())
    choose(app, "icon_play")
    app.pet.age_s = config.BABY_MINUTES * 60 - 1
    wait(app, 2_000)
    assert app.pet.stage == CHILD
    assert isinstance(app.screen, screens.Still)
    wait(app, 11_000)
    assert isinstance(app.screen, screens.GrowUp)


def test_knock_and_shake_on_the_home_screen():
    app = make(hatched())
    press(app, "tap")
    assert app.screen.reaction == "heart"
    press(app, "shake")
    assert app.pet.dizzy
    app.pet.asleep = True
    wait(app, 30_000)
    press(app, "tap")
    assert not app.pet.asleep
    assert app.screen.reaction == "grumpy"


def test_death_and_a_new_egg():
    app = make(hatched())
    app.pet.sick = True
    app.pet.stats["health"] = 0.01
    wait(app, 2_000)
    assert app.pet.stage == DEAD
    assert isinstance(app.screen, screens.GameOver)
    wait(app, 1_000)
    press(app, "a")
    assert isinstance(app.screen, screens.GameOver)
    press(app, "b")
    assert app.pet.stage == EGG
    assert isinstance(app.screen, screens.Hatch)


def test_a_whole_life_with_buttons_and_knocks_only():
    app = make()
    app.speed = config.DEBUG_SPEED
    press(app, *["tap"] * 8)
    for second in range(75):
        wait(app, 1_000)
        if isinstance(app.screen, screens.GrowUp):
            press(app, "b")
        if second % 15 == 0:
            look_after(app.pet)
    assert app.pet.stage == ADULT


def test_screen_turns_off_and_the_waking_press_does_nothing_else():
    app = make(hatched())
    wait(app, config.SCREEN_OFF_MS)
    assert not app.screen_on
    assert not app.needs_draw()
    press(app, "a")
    assert app.screen_on
    assert app.screen.selected is None
    press(app, "a")
    assert app.screen.selected == 0


def test_led_blinks_only_when_something_is_wrong():
    app = make(hatched())
    lights = set()
    for _ in range(40):
        wait(app, 50)
        lights.add(app.led_on)
    assert lights == {False}
    app.pet.mess = 1
    for _ in range(40):
        wait(app, 50)
        lights.add(app.led_on)
    assert lights == {False, True}


def test_quick_actions_share_one_save():
    app = make(hatched())
    choose(app, "icon_clean")
    choose(app, "icon_clean")
    assert app.store.saves == 0
    wait(app, 3_000)
    assert app.store.saves == 1
    wait(app, config.SAVE_EVERY_MS - 5_000)
    assert app.store.saves == 1
    wait(app, 6_000)
    assert app.store.saves == 2


def test_the_pet_is_still_there_after_a_restart(tmp_path):
    path = str(tmp_path / "save.json")
    app = App(SaveFile(path))
    press(app, "b", *["tap"] * 8)
    wait(app, 10_000)
    assert App(SaveFile(path)).pet.stage == BABY


def test_redraws_are_limited():
    app = make(hatched())
    app.screen.react("heart", 5_000)
    drawn = 0
    for _ in range(200):  # one second
        app.update(5)
        if app.needs_draw():
            picture(app)
            drawn += 1
    assert 8 <= drawn <= 13


@pytest.mark.parametrize("form", ["calm", "normal", "wild", None])
@pytest.mark.parametrize("trouble", ["", "sick", "asleep", "dizzy", "mess"])
def test_the_pet_never_enters_the_yellow_band(form, trouble):
    pet = grown_up() if form else hatched()
    pet.form = form
    app = make(pet)
    app.screen.selected = None
    pet.stats = dict.fromkeys(pet.stats, 80)
    pet.sick = trouble == "sick"
    pet.asleep = trouble == "asleep"
    pet.mess = 3 if trouble == "mess" else 0
    pet._dizzy_ms = 5000 if trouble == "dizzy" else 0
    for frame in (0, 1):
        app.frame = frame
        screen = picture(app)
        assert any(screen.pixel(x, 62) for x in range(40, 90))
        # Only the icons may light the yellow band, and they end at row 12.
        assert not any(screen.pixel(x, y) for x in range(128) for y in range(13, 17))


@pytest.mark.parametrize("reaction", ["meal", "snack", "clean", "med", "heart", "grumpy", "no"])
def test_every_reaction_can_be_drawn(reaction):
    app = make(hatched())
    app.screen.react(reaction)
    while app.screen.reaction:
        app.update(100)
        picture(app)
