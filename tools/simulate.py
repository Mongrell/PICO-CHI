"""Play a whole life in the terminal, without the Pico.

Run from the repo root:
    python tools/simulate.py                         no care at all
    python tools/simulate.py --care 30               cared for every 30 minutes
    python tools/simulate.py --care 30 --rough       shaken instead of tapped
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from game.pet import DEAD, EGG, Pet  # noqa: E402
from helpers import MINUTE, look_after  # noqa: E402


def describe(pet):
    words = [pet.form + " adult" if pet.form and pet.alive else pet.stage]
    if pet.sick and pet.alive:
        words.append("sick")
    if pet.asleep:
        words.append("asleep")
    return ", ".join(words)


def show(minute, pet):
    numbers = "  ".join(f"{name} {value:3.0f}" for name, value in pet.stats.items())
    print(f"{minute // 60}h{minute % 60:02}  {describe(pet):24} {numbers}")


def main():
    parser = argparse.ArgumentParser(description="Simulate one PICO-CHI life.")
    parser.add_argument("--care", type=int, default=0, help="minutes between visits")
    parser.add_argument("--rough", action="store_true", help="shake it, do not tap it")
    parser.add_argument("--hours", type=int, default=8, help="when to stop")
    options = parser.parse_args()

    pet = Pet()
    while pet.stage == EGG:
        pet.tap()
    show(0, pet)
    last = describe(pet)

    for minute in range(1, options.hours * 60 + 1):
        pet.update(MINUTE)
        if options.care and minute % 5 == 0 and not pet.asleep:
            pet.shake() if options.rough else pet.tap()
        if options.care and minute % options.care == 0:
            look_after(pet)
        if describe(pet) != last:
            show(minute, pet)
            last = describe(pet)
        if pet.stage == DEAD:
            print("Goodbye.")
            return
    print("Still going:")
    show(options.hours * 60, pet)


if __name__ == "__main__":
    main()
