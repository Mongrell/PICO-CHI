# PICO-CHI

A Tamagotchi-style virtual pet on a Raspberry Pi Pico, written in MicroPython.

The twist is a vibration sensor: the pet feels when you knock, shake or hold
still. How gently you treat it while it grows up decides which adult it becomes.

![Simulated PICO-CHI screens](docs/images/PICO-CHI_screens.png)

*Simulated screens, not photos of the device.*

## Status

In development. Target for v1.0: 3 January 2027.

- [ ] Pet logic and tests on the PC
- [ ] Wiring, screen, buttons and sensor
- [ ] Playable with buttons only
- [ ] Vibration features
- [ ] Saving, balancing and polish
- [ ] v1.0

## How to play

This is the design for v1.0. Full details are in [docs/rules.md](docs/rules.md).

| Do this | To |
|---|---|
| Press **A** | Move to the next option |
| Press **B** | Confirm |
| Press **C** | Go back |
| **Knock** gently on the board or desk | Hatch the egg, or pet your PICO-CHI |
| **Shake** the board | Make it dizzy and grumpy |

Keep it fed, happy, rested and clean. A neglected pet gets sick and can die.
Handle it gently, roughly or somewhere in between to get a calm, wild or normal
adult.

## Parts

- Raspberry Pi Pico with header pins
- 0.96" 128x64 yellow/blue OLED, SSD1306, 4-pin I2C
- 3-wire vibration sensor module, 3.3-5V
- 3 tactile push buttons, 12x12 mm
- Full-size breadboard and jumper wires
- USB data cable

## Wiring

| Part | Pin | Pico |
|---|---|---|
| OLED | SDA | GP4 (pin 6) |
| OLED | SCL | GP5 (pin 7) |
| Button A | Signal | GP10 (pin 14) |
| Button B | Signal | GP11 (pin 15) |
| Button C | Signal | GP12 (pin 16) |
| Vibration sensor | OUT | GP16 (pin 21) |
| OLED and sensor | VCC | 3V3(OUT) (pin 36) |
| Everything | GND | GND (pins 3 and 38) |

> **Before connecting power**
> - Use 3V3(OUT), never VBUS (pin 40). VBUS is 5V and Pico inputs are not 5V
>   tolerant.
> - Follow the labels printed on your modules. Some screens swap GND and VCC.

![Connection map](docs/images/PICO-CHI_connection_map.png)

A full [breadboard layout](docs/images/PICO-CHI_breadboard_layout.png) is also
available.

## Setup

1. Install [VS Code](https://code.visualstudio.com/) and the
   [MicroPico](https://github.com/paulober/MicroPico) extension.
2. Download the [MicroPython](https://micropython.org/download/) `.uf2` file for
   your exact Pico model.
3. Hold **BOOTSEL** while plugging in the Pico, then drag the `.uf2` file onto
   the `RPI-RP2` drive.
4. Install the `ssd1306` screen driver on the Pico.
5. Upload the **contents** of `src/` to the Pico.

## Tests

The game logic runs on a normal PC, with no Pico needed:

```
pip install pytest
python -m pytest
```

## Project layout

```
src/            uploaded to the Pico
  hw/           screen, buttons, vibration sensor
  game/         pet, life stages, rules (no hardware code)
  ui/           screens, sprites, menu
tests/          run on the PC
tools/          PC scripts, such as the sprite converter
art/sprites/    source PNG files for the sprites
docs/           game rules and images
CLAUDE.md       instructions for AI coding tools
```

To change the artwork, edit the PNG files in `art/sprites/`, then run:

```
pip install pillow
python tools/png_to_sprites.py
```

## What I learned

*To be written at the end of the project.*