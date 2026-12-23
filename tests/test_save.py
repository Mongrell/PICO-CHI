"""Saving, loading and broken save files."""
import json
import os

import pytest
from game.pet import CHILD, EGG, Pet
from game.save import SaveFile
from helpers import MINUTE, grown_up, hatched, live


@pytest.fixture
def store(tmp_path):
    return SaveFile(str(tmp_path / "save.json"))


def test_no_file_means_no_pet(store):
    assert store.load() is None


@pytest.mark.parametrize("make", [Pet, hatched, lambda: grown_up(rough=20)])
def test_a_saved_pet_comes_back_the_same(store, make):
    pet = make()
    pet.mess = 2
    assert store.save(pet)
    assert store.load().to_dict() == pet.to_dict()


def test_a_loaded_pet_lives_on_exactly_like_the_original(store):
    pet = hatched()
    live(pet, 30)
    store.save(pet)
    copy = store.load()
    live(pet, 45)
    live(copy, 45)
    assert copy.to_dict() == pet.to_dict()


def test_saving_twice_keeps_the_newest(store):
    pet = hatched()
    store.save(pet)
    pet.update(12 * MINUTE)
    store.save(pet)
    assert store.load().stage == CHILD
    assert not os.path.exists(store.spare)


@pytest.mark.parametrize("text", [
    "", "{", "[]", "null", "{}", '{"version": 99, "pet": {}}', '{"version": 1, "pet": {}}',
])
def test_a_broken_file_is_ignored(store, text):
    with open(store.path, "w") as file:
        file.write(text)
    assert store.load() is None


@pytest.mark.parametrize("name, value", [
    ("stage", "dragon"), ("stage", "adult"), ("form", "evil"), ("age_s", -5),
    ("mess", "lots"), ("stats", {}), ("stats", None),
])
def test_nonsense_in_the_file_is_ignored(store, name, value):
    store.save(hatched())
    with open(store.path) as file:
        data = json.load(file)
    data["pet"][name] = value
    with open(store.path, "w") as file:
        json.dump(data, file)
    assert store.load() is None


def test_power_lost_while_writing_keeps_the_old_save(store):
    store.save(hatched())
    with open(store.spare, "w") as file:
        file.write('{"version": 1, "pe')
    assert store.load().stage != EGG


def test_power_lost_before_the_rename_uses_the_spare(store):
    store.save(hatched())
    os.rename(store.path, store.spare)
    assert store.load().stage != EGG
