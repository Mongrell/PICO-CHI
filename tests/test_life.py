"""Hatching, growing up, sickness and death."""
import pytest
from helpers import MINUTE, grown_up, hatched, live, look_after

from game.pet import ADULT, BABY, CHILD, DEAD, EGG, Pet


def test_eighth_tap_hatches_the_egg():
    pet = Pet()
    for _ in range(7):
        pet.tap()
    assert pet.stage == EGG
    pet.tap()
    assert pet.stage == BABY


def test_an_egg_does_not_age():
    pet = Pet()
    live(pet, 60)
    assert pet.stage == EGG
    assert pet.age_s == 0


def test_a_shaken_egg_ignores_taps_for_ten_seconds():
    pet = Pet()
    pet.tap()
    pet.shake()
    pet.update(9_999)
    assert not pet.tap()
    pet.update(1)
    assert pet.tap()
    assert pet.egg_taps == 2


def test_stage_changes_at_10_and_70_minutes():
    pet = hatched()
    pet.update(10 * MINUTE - 1)
    assert pet.stage == BABY
    pet.update(1)
    assert pet.stage == CHILD
    for _ in range(59):
        live(pet, 1)
        look_after(pet)
    pet.update(MINUTE - 1)
    assert pet.stage == CHILD
    pet.update(1)
    assert pet.stage == ADULT


def test_adult_loses_stats_more_slowly():
    pet = grown_up()
    before = pet.stats["fullness"]
    live(pet, 5)
    assert before - pet.stats["fullness"] == pytest.approx(5 * 0.6)


def test_starving_for_ten_minutes_makes_it_sick():
    pet = hatched()
    pet.stats["fullness"] = 0
    pet.update(10 * MINUTE - 1000)
    assert not pet.sick
    pet.update(1000)
    assert pet.sick


def test_being_dirty_for_ten_minutes_makes_it_sick():
    pet = hatched()
    pet.stats["hygiene"] = 19
    live(pet, 9)
    assert not pet.sick
    live(pet, 1)
    assert pet.sick


def test_eating_in_time_prevents_sickness():
    pet = hatched()
    pet.stats["fullness"] = 0
    live(pet, 9)
    pet.feed_meal()
    live(pet, 5)
    assert not pet.sick


def test_two_doses_cure_sickness():
    pet = hatched()
    assert not pet.give_medicine()
    pet.sick = True
    pet.stats["health"] = 50
    assert pet.give_medicine()
    assert pet.sick
    assert pet.give_medicine()
    assert not pet.sick
    assert pet.stats["health"] == 70


def test_sickness_costs_health_and_doubles_unhappiness():
    pet = hatched()
    pet.sick = True
    live(pet, 5)
    assert pet.stats["health"] == pytest.approx(95)
    assert pet.stats["happiness"] == pytest.approx(50 - 5 * 1.2 * 2)


def test_each_empty_stat_costs_health():
    pet = hatched()
    pet.stats["fullness"] = 0
    pet.stats["happiness"] = 0
    live(pet, 4)
    assert pet.stats["health"] == pytest.approx(100 - 4 * 2 * 0.5)


def test_health_recovers_only_when_well_kept():
    well, hungry = hatched(), hatched()
    for pet in (well, hungry):
        pet.stats["health"] = 50
        pet.stats["happiness"] = 90
        pet.stats["fullness"] = 90
    hungry.stats["fullness"] = 40
    live(well, 5)
    live(hungry, 5)
    assert well.stats["health"] == pytest.approx(51)
    assert hungry.stats["health"] == 50


def test_with_no_care_it_gets_sick_then_dies():
    pet = hatched()
    was_sick = False
    minutes = 0
    while pet.stage != DEAD:
        live(pet, 1)
        minutes += 1
        was_sick = was_sick or pet.sick
        assert minutes < 200
    assert was_sick
    assert 95 <= minutes <= 100


def test_cared_for_every_30_minutes_it_is_never_sick():
    pet = hatched()
    for minute in range(1, 8 * 60 + 1):
        live(pet, 1)
        assert not pet.sick
        if minute % 30 == 0:
            look_after(pet)
    assert pet.stage == ADULT


def test_nothing_changes_after_death():
    pet = hatched()
    pet.stats["health"] = 2
    pet.feed_snack()
    assert pet.stage == DEAD
    before = dict(pet.stats)
    live(pet, 10)
    assert not pet.feed_meal()
    assert not pet.tap()
    assert not pet.shake()
    assert pet.stats == before
