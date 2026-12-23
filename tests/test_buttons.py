"""Debouncing, short and long presses."""
from hw.buttons import Button


def feed(button, pressed, ms, step=5):
    events = [button.update(step, pressed) for _ in range(ms // step)]
    return [event for event in events if event]


def test_twenty_bouncy_presses_give_twenty_events():
    button = Button("a")
    events = []
    for _ in range(20):
        for bounce in (True, False, True, False):
            events += feed(button, bounce, 5)
        events += feed(button, True, 100)
        for bounce in (False, True, False, True):
            events += feed(button, bounce, 5)
        events += feed(button, False, 100)
    assert events == ["a"] * 20


def test_a_quick_glitch_is_ignored():
    button = Button("a")
    assert feed(button, True, 15) == []
    assert feed(button, False, 100) == []


def test_long_press_is_reported_once():
    button = Button("b")
    assert feed(button, True, 3000) == ["b", "b_long"]
    assert feed(button, False, 100) == []
    assert feed(button, True, 100) == ["b"]
