# Game rules

Source of truth for how the pet behaves. Code follows this page. All numbers
belong in `src/config.py` so they can be tuned.

Time is counted in **powered-on minutes**. It pauses while the Pico is unplugged.
Debug mode runs 60 times faster (1 second = 1 game minute).

## Stats

All run 0-100, and **100 is always good**.

| Stat | Baby starts at | Lost per minute (Child) |
|---|---|---|
| Fullness | 50 | 1.0 |
| Happiness | 50 | 0.8 |
| Energy | 80 | 0.5 |
| Hygiene | 100 | 0.3, plus 1.0 per mess on screen |
| Health | 100 | See Health |

Multiply the loss by life stage: **Baby 1.5, Child 1.0, Adult 0.6**.
While asleep, fullness, happiness and hygiene fall at 30% of that, and energy
rises by 3 per minute.

## Life stages

| Stage | Lasts | Moves on when |
|---|---|---|
| Egg | Until hatched | 8 taps |
| Baby | 10 min | Time |
| Child | 60 min | Time; handling picks the adult |
| Adult | Rest of its life | Health reaches 0 |

Asleep and Sick are conditions on top of a stage, not stages. A pet can be both.
There is no old age in v1: only neglect ends a life.

**Egg:** it has no stats. Cracks show at 3 and 6 taps. A shake scares it, and
taps do nothing for 10 seconds.

## Care actions

| Action | Effect | Refused when |
|---|---|---|
| Meal | Fullness +30 | Fullness 90 or more |
| Snack | Fullness +10, happiness +10, health -2 | Sick |
| Play | Win: happiness +25. Lose: +5. Both: energy -10 | Sick, or energy under 15 |
| Clean | Removes all mess, hygiene to 100 | Never |
| Sleep | Falls asleep | Energy 90 or more |
| Medicine | 2 doses cure sickness, then health +20 | Not sick |

- While asleep, only Status, Clean and Medicine work.
- The pet wakes by itself at 100 energy and falls asleep by itself at 0.
- One mess appears every 25 minutes awake, up to 3 on screen.

## Health, sickness and death

- **Gets sick:** fullness at 0 for 10 minutes, or hygiene under 20 for 10
  minutes.
- **While sick:** health -1 per minute, and happiness falls twice as fast.
- **Neglect:** health -0.5 per minute for each of fullness, happiness and
  hygiene that is at 0.
- **Recovers:** health +0.2 per minute when it is losing none and the other four
  stats are all 50 or more.
- **Dies:** health reaches 0. Show game over, then a new egg.

**Alert** (blinking icon and LED): any stat under 25, any mess, or sick.

## Handling

A **tap** is a gentle knock on the board or desk, felt by the vibration sensor.
It is not a button press.

| Event | Reaction | Counts as |
|---|---|---|
| Tap, awake | Happiness +3, then a 30 second cooldown | Gentle +1 |
| Shake, awake | Dizzy for 5 seconds, happiness -10, then a 10 second cooldown | Rough +1 |
| Tap, asleep | Wakes grumpy, happiness -10 | Rough +1 |
| Shake, asleep | Wakes upset, happiness -20 | Rough +2 |

- Events during a cooldown do nothing and are not counted.
- Handling is counted only while Baby or Child.
- During the mini-game, movement affects the mini-game only.

## Which adult it becomes

Decided once, when Child ends. Gentle share = gentle / (gentle + rough).

| Adult | Condition | Perk |
|---|---|---|
| Calm | Gentle share 70% or more | Happiness falls 25% slower |
| Wild | Gentle share 30% or less | Loves shakes: +3 happiness, no dizziness |
| Normal | Anything between, or fewer than 10 events in total | None |

## Mini-game: Don't Wake the Baby

Hold the board still for 10 seconds while the screen tries to distract you. Any
movement loses. Ignore the first second, so the button press that starts the game
does not count.

## Order of each update

1. Age and life stage
2. Stat losses and gains
3. Mess
4. Sickness
5. Health and death
6. Falling asleep or waking up

## Tests this page needs

- Stats never leave 0-100.
- With no care at all, the pet falls sick, then dies, at roughly 95-100 minutes.
- Cared for every 30 minutes, it never falls sick in 8 hours.
- Gentle shares of exactly 70% and 30%, and 9 versus 10 events, pick the right
  adult.
- Tapping during a cooldown changes nothing.
