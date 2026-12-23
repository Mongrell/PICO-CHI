"""Show every sprite on the real screen, one per second.

Needs the ssd1306 driver on the Pico. Run it from VS Code; stop with Ctrl+C.
"""
import time

import ssd1306
from machine import I2C, Pin

from ui import draw
from ui.sprites import SPRITES

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000)
screen = ssd1306.SSD1306_I2C(128, 64, i2c)
ICONS = ("icon_feed", "icon_play", "icon_clean", "icon_sleep", "icon_med", "icon_status")

step = 0
while True:
    for name in sorted(SPRITES):
        for frame in range(max(2, len(SPRITES[name][2]))):
            screen.fill(0)
            for slot, icon in enumerate(ICONS):
                draw.icon(screen, icon, slot, selected=slot == step % 6)
            draw.pet(screen, name, frame)
            screen.hline(0, 63, 128, 1)
            screen.show()
            time.sleep_ms(500)
        print(name)
        step += 1
