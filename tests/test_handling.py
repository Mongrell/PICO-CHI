"""Taps, shakes and the adult they lead to."""
import pytest
from helpers import grown_up, hatched, live

from game.pet import CALM, NORMAL, WILD, choose_adult


def test_tap_makes_it_happy_then_cools_down():
    pet = hatched()
    assert pet.tap()
    assert pet.stats["happiness"] == 53
    assert pet.gentle == 1

    assert not pet.tap()
    assert pet.stats["happiness"] == 53
    assert pet.gentle == 1

    pet.update(29_999)
    assert not pet.tap()
    pet.update(1)
    assert pet.tap()
    assert pet.gentle == 2


def test_shake_makes_it_dizzy_for_five_seconds():
    pet = hatched()
    assert pet.shake()
    assert pet.stats["happiness"] == 40
    assert pet.rough == 1
    assert pet.dizzy
    pet.update(4_999)
    assert pet.dizzy
    pet.update(1)
    assert not pet.dizzy


def test_shake_cools_down_for_ten_seconds():
    pet = hatched()
    pet.shake()
    pet.update(9_999)
    assert not pet.shake()
    assert pet.rough == 1
    pet.update(1)
    assert pet.shake()


def test_reactions_keep_their_length_at_debug_speed():
    pet = hatched()
    pet.shake()
    pet.update(4_000, speed=60)
    assert pet.dizzy


@pytest.mark.parametrize("event, happiness, rough", [("tap", 40, 1), ("shake", 30, 2)])
def test_waking_it_up_is_rough(event, happiness, rough):
    pet = hatched()
    pet.sleep()
    getattr(pet, event)()
    assert not pet.asleep
    assert pet.stats["happiness"] == happiness
    assert pet.rough == rough
    assert pet.gentle == 0


@pytest.mark.parametrize("gentle, rough, form", [
    (7, 3, CALM),     # exactly 70%
    (69, 31, NORMAL),
    (31, 69, NORMAL),
    (3, 7, WILD),     # exactly 30%
    (10, 0, CALM),
    (0, 10, WILD),
    (9, 0, NORMAL),   # too few events to tell
    (0, 9, NORMAL),
    (0, 0, NORMAL),
])
def test_choose_adult(gentle, rough, form):
    assert choose_adult(gentle, rough) == form


def test_handling_reaches_every_adult():
    assert grown_up(gentle=20).form == CALM
    assert grown_up(rough=20).form == WILD
    assert grown_up().form == NORMAL


def test_handling_stops_counting_once_grown_up():
    pet = grown_up(gentle=20)
    pet.shake()
    assert pet.rough == 0
    assert pet.form == CALM


def test_wild_adult_loves_shakes():
    pet = grown_up(rough=20)
    pet.stats["happiness"] = 50
    assert pet.shake()
    assert pet.stats["happiness"] == 53
    assert not pet.dizzy


def test_calm_adult_stays_happy_longer():
    calm, normal = grown_up(gentle=20), grown_up()
    for pet in (calm, normal):
        pet.stats["happiness"] = 80
        live(pet, 10)
    assert 80 - normal.stats["happiness"] == pytest.approx(10 * 0.8 * 0.6)
    assert 80 - calm.stats["happiness"] == pytest.approx(10 * 0.8 * 0.6 * 0.75)
