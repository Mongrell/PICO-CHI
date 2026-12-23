"""Turning pulses into taps and shakes. The limits themselves are still guesses."""
import config
import pytest
from hw.vibration import Gestures

STEP = 5


@pytest.fixture(autouse=True)
def limits(monkeypatch):
    """Fixed limits, so new measurements in config.py do not break these tests."""
    monkeypatch.setattr(config, "TAP_MIN_PULSES", 2)
    monkeypatch.setattr(config, "SHAKE_MIN_PULSES", 40)
    monkeypatch.setattr(config, "SHAKE_MIN_MS", 400)
    monkeypatch.setattr(config, "SENSOR_QUIET_MS", 150)
    monkeypatch.setattr(config, "SENSOR_IGNORE_AFTER_BUTTON_MS", 150)


def feed(gestures, ms, pulses=0, busy=False):
    events = [gestures.update(STEP, pulses, busy) for _ in range(ms // STEP)]
    return [event for event in events if event]


def test_stillness_gives_nothing():
    assert feed(Gestures(), 5000) == []


def test_a_short_burst_is_one_tap():
    gestures = Gestures()
    assert feed(gestures, 20, pulses=1) + feed(gestures, 500) == ["tap"]


def test_two_knocks_are_two_taps():
    gestures = Gestures()
    events = []
    for _ in range(2):
        events += feed(gestures, 20, pulses=1) + feed(gestures, 250)
    assert events == ["tap", "tap"]


def test_too_few_pulses_are_ignored():
    gestures = Gestures()
    assert feed(gestures, 5, pulses=1) + feed(gestures, 500) == []


def test_a_long_rattle_is_one_shake_and_no_tap():
    gestures = Gestures()
    events = []
    for _ in range(20):  # weak pulses, 50 ms apart, for a second
        events += feed(gestures, 5, pulses=1) + feed(gestures, 45)
    assert events + feed(gestures, 500) == ["shake"]


def test_a_violent_shake_is_noticed_early():
    assert feed(Gestures(), 50, pulses=10) == ["shake"]


def test_a_button_press_is_not_a_tap():
    gestures = Gestures()
    events = feed(gestures, 10, pulses=1)  # the finger lands
    events += feed(gestures, 100, pulses=1, busy=True)
    events += feed(gestures, 100, pulses=1)  # it still rattles after letting go
    assert events + feed(gestures, 500) == []


def test_a_tap_counts_again_after_a_button_press():
    gestures = Gestures()
    feed(gestures, 100, pulses=1, busy=True)
    feed(gestures, 200)
    assert feed(gestures, 20, pulses=1) + feed(gestures, 500) == ["tap"]
