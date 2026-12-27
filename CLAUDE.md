# PICO-CHI

A classic Tamagotchi-style pet on a Raspberry Pi Pico and a breadboard. The twist: a vibration sensor lets the
pet feel taps, shakes and stillness, and gentle or rough handling decides which
adult it grows into.

This is a learning project. Explain hardware and MicroPython choices briefly
when you make them.

## Stack

- MicroPython on a Raspberry Pi Pico (RP2040, 264 KB RAM, 2 MB flash)
- VS Code with the MicroPico extension
- pytest on the PC for game logic
- Python only. Do not suggest C++, PlatformIO or the Arduino IDE unless
  MicroPython has been measured and cannot do the job.

## Hardware

| Part | Pico pin | Notes |
|---|---|---|
| OLED SDA | GP4 | I2C0, 400 kHz, address usually 0x3C (confirm with a scan) |
| OLED SCL | GP5 | I2C0 |
| Button A (next) | GP11 | To GND, internal pull-up, pressed = 0 |
| Button B (confirm) | GP12 | Same |
| Button C (back) | GP13 | Same |
| Vibration sensor out | GP16 | Rests low (0), pulses high when moved |
| Onboard LED | "LED" | Attention light |

- Power the OLED and the sensor from 3V3(OUT), never VBUS. Pico pins are not
  5V tolerant.
- The vibration part is a sensor (input). It cannot buzz.
- There is no buzzer, motor or battery-backed clock. Do not write code that
  assumes them.
- Pin numbers live only in `src/config.py`.

## Screen

- 0.96" SSD1306, 128x64, 1-bit, 4-pin I2C.
- Expected split: rows 0-15 yellow, rows 16-63 blue. The colours are fixed in
  the glass and cannot be changed in code.
- Yellow band: menu icons and alerts. Blue area (128x48): the pet.
  Sprites must not cross row 16.
- A full `show()` sends about 1 KB and takes roughly 25 ms, during which nothing
  else runs. Redraw only when something changed, at 10-15 fps at most.

## Folders

```
src/            uploaded to the Pico
  main.py       starts the game on the Pico: hardware in, picture out
  check_hardware.py, measure_sensor.py   run by hand to test the wiring
  config.py     pins and tuning values
  hw/           screen, buttons, vibration sensor
  game/         pet, life stages, rules
  ui/           app (game flow), screens, sprites, drawing
tests/          run on the PC
tools/          PC scripts, such as the PNG to sprite converter
art/sprites/    source PNG files for the sprites
docs/images/    wiring diagrams and approved v1 screen designs
tools/pc/       stand-in for framebuf, never uploaded to the Pico
docs/rules.md   the game rules
```

## Running it

- `python -m pytest` runs every test on the PC.
- `python tools/preview.py` plays the game in a window (`--new`, `--fast`).
- `python tools/simulate.py` plays a life in the terminal.
- On the Pico, hold C at power-on to skip the game, or A for debug speed.

## Rules for the code

1. `src/game/` never imports `machine`, `framebuf` or anything from `hw/` or
   `ui/`. It must run on a normal PC.
2. Game code receives elapsed time as an argument. It never reads a clock.
3. Randomness in `game/` is passed in too, so tests can control it.
4. The main loop never blocks: read inputs, update pet, draw. No `sleep()`
   longer than about 10 ms.
5. Compare times with `time.ticks_ms()` and `time.ticks_diff()`, never by plain
   subtraction.
6. Interrupt handlers only count or set a flag. No printing, drawing or
   creating objects in them.
7. Avoid creating new objects every frame. Reuse buffers.
8. Do not use modules MicroPython lacks, such as `dataclasses`, `typing` or
   `enum`. If unsure whether something exists, say so.
9. `docs/rules.md` is the source of truth for game behaviour. If code and rules
   disagree, ask before changing either.

## Decisions already made

- Target: v1.0 on 3 January 2027. Tasks and dates are in Asana.
- Only neglect can kill the pet in v1. There is no old age.
- The v1 look is approved: follow `docs/images/PICO-CHI_screens.png`.
- `src/ui/sprites.py` is generated. Never edit it by hand: change the PNG files
  in `art/sprites/` and run `python tools/png_to_sprites.py`.
- Draw through `src/ui/draw.py`. It and the sprites have been checked on a PC
  only, not yet in MicroPython on the Pico.
- `hw/` was written before the hardware was connected. Its logic is tested on the
  PC, but nothing in it is confirmed on the device yet.
- The sensor limits in `config.py` were measured on 27 December 2026.
- Not in v1: buzzer, vibration motor, battery, clock module.

## Vibration sensor

- "Tap" always means a gentle knock on the board or desk, picked up by this
  sensor. It is never a button. Buttons are "pressed". On screen, say "knock".
- Count pulses in a short time window, then emit TAP, SHAKE or STILL. Never
  react to a single pulse.
- Ignore the sensor for about 150 ms around any button press, because pressing
  a button shakes the breadboard.
- It reports movement only, not direction or true strength.
- Thresholds go in `config.py` and come from measurements, not guesses.

## Saving

- JSON on flash, with a version number.
- Save after player actions and every few minutes, never every tick.
- Write to a temporary file, then rename it over the old save.
- A missing or broken save starts a new egg and must not crash.
- Time pauses while the Pico is unplugged.

## How we work

- One Asana task per branch. Keep changes to that task.
- Before coding, give a short plan and name the files you will touch.
- Any change in `src/game/` comes with tests. Run `pytest` before saying it is
  done.
- You cannot see the hardware. For anything in `hw/` or `ui/`, finish with exact
  steps for me to check on the device, and do not claim it works until I confirm.
- Ask before adding a library.
- A task is done only when its "Done when" line in Asana is true.
