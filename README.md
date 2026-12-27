# PICO-CHI

A Tamagotchi-style virtual pet on a Raspberry Pi Pico, written in MicroPython.

The twist is a vibration sensor: the pet feels when you knock, shake or hold
still. How gently you treat it while it grows up decides which adult it becomes.

![PICO-CHI screens](docs/images/PICO-CHI_screens.png)

*Simulated screens. The lettering on the device looks slightly different.*

**Status:** v1.0, running on real hardware. You can also
[play it on a PC](#play-on-a-pc) without any parts.

## How to play

| Do this | To |
|---|---|
| Press **A** | Move to the next option |
| Press **B** | Confirm |
| Press **C** | Go back |
| **Knock** gently on the board or desk | Hatch the egg, or pet your PICO-CHI |
| **Shake** the board | Make it dizzy and grumpy |

Press **B** on the start screen, then knock **8 times** to hatch the egg.

### Looking after it

The menu icons, from left to right:

| Icon | What it does |
|---|---|
| Feed | A meal fills it up. A snack makes it happier, but costs a little health |
| Play | The mini-game, Don't Wake the Baby |
| Clean | Clears up any mess |
| Sleep | Restores energy |
| Medicine | Two doses cure sickness |
| Status | Shows food, joy, rest, wash and health |

A blinking **!** and the Pico's LED mean it needs you. Visit about every 30
minutes and it stays healthy. With no care at all, it gets sick in under an hour
and dies after about an hour and a half.

### Don't Wake the Baby

Hold the board perfectly still for 10 seconds while the screen tries to distract
you. Any movement loses, even a button press.

### Growing up

It is a baby for 10 minutes and a child for an hour. How you handle it in that
time decides the adult:

| Adult | How to get it | What is special |
|---|---|---|
| Calm | Mostly gentle knocks | Stays happy for longer |
| Wild | Mostly shakes | Loves being shaken |
| Normal | A mix, or very little handling | None |

### Good to know

- The pet is saved on the Pico, so it survives losing power. Time stands still
  while it is unplugged.
- The screen turns off after 2 minutes. Any button or knock wakes it.
- Hold **A** while plugging in for fast mode, where 1 second is 1 game minute. It
  has its own save, so your real pet is safe.
- Hold **C** while plugging in to skip the game, for working on the code.

The exact numbers are in [docs/rules.md](docs/rules.md).

## Parts

- Raspberry Pi Pico with header pins
- 0.96" 128x64 yellow/blue OLED screen, SSD1306, 4-pin I2C
- 3-wire vibration sensor module, 3.3-5V
- 3 push buttons, 12x12 mm
- Full-size breadboard (63 columns) and jumper wires
- USB **data** cable. Some cables only charge

## Wiring

Do all of this with the USB unplugged.

| Part | Its pin | Pico pin |
|---|---|---|
| Screen | SDA | 6 (GP4) |
| Screen | SCL | 7 (GP5) |
| Button A | One leg | 15 (GP11) |
| Button B | One leg | 16 (GP12) |
| Button C | One leg | 17 (GP13) |
| Vibration sensor | OUT | 21 (GP16) |
| Screen and sensor | VCC | 36 (3V3 OUT) |
| Screen, sensor and buttons | GND | 3 and 38 (GND) |

The buttons need no resistors. For each one, use two legs that are diagonally
opposite.

> **Check before connecting power**
> - Take power from 3V3 OUT (pin 36), never VBUS (pin 40). VBUS is 5V, and Pico
>   inputs are not 5V tolerant.
> - Follow the labels printed on your modules. Some screens swap GND and VCC, and
>   getting that wrong can destroy the screen.

![Connection map](docs/images/PICO-CHI_connection_map.png)

![Breadboard layout](docs/images/PICO-CHI_breadboard_layout.png)

## Setup

1. **Install the tools.** You need [VS Code](https://code.visualstudio.com/) with
   the [MicroPico](https://github.com/paulober/MicroPico) extension, and Python 3
   with `pip install mpremote`.
2. **Flash MicroPython.** Hold **BOOTSEL** while plugging in the Pico, then drag
   the `.uf2` file from `pico_drivers/` onto the `RPI-RP2` drive. That file is
   v1.29.0 for the original Pico. For a Pico W or Pico 2,
   [download the right one](https://micropython.org/download/).
3. **Install the screen driver.** Close VS Code first, then run:
   ```
   mpremote mip install ssd1306
   ```
4. **Upload the game.** Open this folder in VS Code, wait until the Pico shows as
   connected, press Ctrl+Shift+P and run **MicroPico: Upload project to Pico**.
   Only `src/` is uploaded, which is set in `.vscode/settings.json`.
5. **Check the wiring.** Open `src/check_hardware.py` and run **MicroPico: Run
   current file on Pico**. It draws a test picture and prints every button press,
   knock and shake.
6. **Play.** Close VS Code, unplug the Pico and plug it back in.

### Starting over with a new egg

Close VS Code and run this, then plug the Pico in again:

```
mpremote rm :save.json
```

### If something goes wrong

| Problem | Try this |
|---|---|
| Stuck on the start screen | Close VS Code and plug the Pico in again. MicroPico stops the game when it connects |
| `mpremote` finds no device | Close VS Code. Only one program can use the Pico at a time |
| No `RPI-RP2` drive | Use another USB cable, one that carries data |
| `No screen found` | Unplug, then check the screen's four wires. SDA and SCL are easy to swap |
| `no module named 'ssd1306'` | Repeat setup step 3 |
| A button does nothing | Check that its other leg goes to GND |
| Knocks are missed, or come from nowhere | Run `src/measure_sensor.py`, then adjust the sensor limits in `src/config.py` |

## Play on a PC

The same game runs in a window, with no Pico needed:

```
python tools/preview.py --new
```

A, B and C are the buttons, K knocks, S shakes and F switches fast mode. Leave out
`--new` to carry on with your last pet.

## Development

```
pip install pytest
python -m pytest                      run all the tests
python tools/simulate.py --care 30    play a whole life in the terminal
```

To change the artwork, edit the PNG files in `art/sprites/`, then run:

```
pip install pillow
python tools/png_to_sprites.py
```

Every pin, speed and limit is in `src/config.py`.

```
src/              uploaded to the Pico
  main.py         starts the game
  config.py       pins and tuning numbers
  hw/             screen, buttons, vibration sensor
  game/           pet, saving, mini-game (no hardware code)
  ui/             game flow, screens, sprites
tests/            run on the PC
tools/            preview, simulator and sprite converter
art/sprites/      source pictures for the sprites
docs/             game rules, wiring and designs
pico_drivers/     MicroPython for the Pico, and a blink test
CLAUDE.md         instructions for AI coding tools
```

## What I learned

- **Keep the game apart from the hardware.** The whole game was playable and
  tested on a laptop before a single wire was connected.
- **Read the part name closely.** A vibration *sensor* feels movement. It cannot
  buzz, and that turned into the best feature of the game.
- **Measure, don't guess.** Knocks gave 6 to 22 pulses and shakes more than 150, so
  telling them apart was easy once the numbers were known.
- **Parts affect each other.** Pressing a button shakes the breadboard, so the
  game ignores the sensor for a moment around each press.
- **Only one program can talk to the Pico.** A game that looked frozen had simply
  been stopped by the editor.

## Ideas for v2

- My own sprite designs
- A vibration motor, so the pet can buzz when it is hungry
- A buzzer for the classic beeps
- Battery power and a case

## Credits

- The PC preview uses the built-in font from
  [MicroPython](https://github.com/micropython/micropython) (MIT License).
- Inspired by the classic virtual pets of the 1990s. Not connected with Bandai or
  the Tamagotchi brand.
