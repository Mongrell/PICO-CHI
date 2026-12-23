"""Shortcuts shared by the tests."""
from game.pet import Pet

MINUTE = 60_000  # milliseconds


def hatched():
    """A baby that has just hatched."""
    pet = Pet()
    for _ in range(8):
        pet.tap()
    return pet


def live(pet, minutes):
    for _ in range(minutes):
        pet.update(MINUTE)


def look_after(pet):
    """Give the pet everything it needs right now."""
    while pet.sick:
        pet.give_medicine()
    while pet.stats["fullness"] <= 70 and pet.feed_meal():
        pass
    if pet.mess or pet.stats["hygiene"] < 50:
        pet.clean()
    for _ in range(3):
        if pet.stats["happiness"] < 70:
            pet.play(won=True)
    if pet.stats["energy"] < 30:
        pet.sleep()


def grown_up(gentle=0, rough=0):
    """An adult that was handled this way as a child."""
    pet = hatched()
    pet.gentle = gentle
    pet.rough = rough
    for minute in range(70):
        live(pet, 1)
        if minute % 10 == 0:
            look_after(pet)
    pet.asleep = False
    return pet
