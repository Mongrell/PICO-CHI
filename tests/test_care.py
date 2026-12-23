"""Stats, decay and care actions."""
import pytest
from helpers import MINUTE, hatched, live

from game.pet import Pet


def test_new_baby_has_the_starting_stats():
    assert hatched().stats == {
        "fullness": 50, "happiness": 50, "energy": 80, "hygiene": 100, "health": 100,
    }


def test_baby_loses_stats_one_and_a_half_times_as_fast():
    pet = hatched()
    live(pet, 4)
    assert pet.stats["fullness"] == pytest.approx(50 - 4 * 1.5)
    assert pet.stats["happiness"] == pytest.approx(50 - 4 * 1.2)
    assert pet.stats["energy"] == pytest.approx(80 - 4 * 0.75)
    assert pet.stats["hygiene"] == pytest.approx(100 - 4 * 0.45)


def test_small_and_large_time_steps_give_the_same_result():
    smooth, jumpy = hatched(), hatched()
    for _ in range(3000):
        smooth.update(40)
    jumpy.update(2 * MINUTE)
    assert smooth.stats == jumpy.stats
    assert smooth.age_s == jumpy.age_s == 120


def test_debug_speed_is_sixty_times_faster():
    normal, debug = hatched(), hatched()
    normal.update(MINUTE)
    debug.update(1000, speed=60)
    assert normal.stats == debug.stats


def test_stats_stay_between_0_and_100():
    pet = hatched()
    for _ in range(200):
        pet.update(MINUTE)
        pet.feed_snack()
        pet.tap()
        pet.play(won=True)
        assert all(0 <= value <= 100 for value in pet.stats.values())


def test_meal():
    pet = hatched()
    assert pet.feed_meal()
    assert pet.stats["fullness"] == 80
    pet.stats["fullness"] = 90
    assert not pet.feed_meal()
    assert pet.stats["fullness"] == 90


def test_snack():
    pet = hatched()
    assert pet.feed_snack()
    assert pet.stats["fullness"] == 60
    assert pet.stats["happiness"] == 60
    assert pet.stats["health"] == 98
    pet.sick = True
    assert not pet.feed_snack()


def test_play_win_and_lose():
    winner, loser = hatched(), hatched()
    assert winner.play(won=True)
    assert loser.play(won=False)
    assert winner.stats["happiness"] == 75
    assert loser.stats["happiness"] == 55
    assert winner.stats["energy"] == loser.stats["energy"] == 70


def test_play_refused_when_tired_or_sick():
    pet = hatched()
    pet.stats["energy"] = 15
    assert pet.can_play()
    pet.stats["energy"] = 14.9
    assert not pet.play(won=True)
    pet.stats["energy"] = 80
    pet.sick = True
    assert not pet.play(won=True)


def test_mess_appears_and_clean_removes_it():
    pet = hatched()
    live(pet, 24)
    assert pet.mess == 0
    live(pet, 1)
    assert pet.mess == 1
    assert pet.clean()
    assert pet.mess == 0
    assert pet.stats["hygiene"] == 100


def test_mess_makes_the_pet_dirty_faster():
    clean, messy = hatched(), hatched()
    messy.mess = 2
    live(clean, 1)
    live(messy, 1)
    assert 100 - clean.stats["hygiene"] == pytest.approx(0.45)
    assert 100 - messy.stats["hygiene"] == pytest.approx(0.45 + 2 * 1.5)


def test_sleep_gives_energy_and_slows_the_rest():
    pet = hatched()
    assert pet.sleep()
    live(pet, 2)
    assert pet.stats["energy"] == pytest.approx(86)
    assert pet.stats["fullness"] == pytest.approx(50 - 2 * 1.5 * 0.3)


def test_sleep_refused_when_full_of_energy():
    pet = hatched()
    pet.stats["energy"] = 90
    assert not pet.sleep()


def test_wakes_at_full_energy_and_drops_off_at_none():
    pet = hatched()
    pet.sleep()
    live(pet, 7)
    assert not pet.asleep
    pet.stats["energy"] = 0.001
    pet.update(1000)
    assert pet.asleep


def test_only_clean_and_medicine_work_while_asleep():
    pet = hatched()
    pet.sick = True
    pet.asleep = True
    assert not pet.feed_meal()
    assert not pet.feed_snack()
    assert not pet.play(won=True)
    assert not pet.sleep()
    assert pet.clean()
    assert pet.give_medicine()


def test_an_egg_refuses_all_care():
    egg = Pet()
    assert not egg.feed_meal()
    assert not egg.feed_snack()
    assert not egg.play(won=True)
    assert not egg.clean()
    assert not egg.sleep()
    assert not egg.give_medicine()
