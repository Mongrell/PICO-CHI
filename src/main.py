"""Starts PICO-CHI when the Pico gets power.

Hold a button while plugging in:
    A  debug speed: 1 second is 1 game minute, with a separate save
    C  do not start the game, for working on the code
"""
import time

import config
from game.save import SaveFile
from hw.buttons import Buttons
from hw.screen import open_screen
from hw.vibration import Vibration
from machine import Pin
from ui.app import App


def run():
    led = Pin("LED", Pin.OUT)
    buttons = Buttons()
    time.sleep_ms(50)
    if buttons.is_down("c"):
        print("C is held: game not started.")
        return
    debug = buttons.is_down("a")

    screen = open_screen()
    vibration = Vibration()
    if debug:
        app = App(SaveFile("debug_" + config.SAVE_FILE), config.DEBUG_SPEED)
    else:
        app = App(SaveFile(config.SAVE_FILE))

    screen_on = True
    before = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        ms = time.ticks_diff(now, before)
        before = now

        events = buttons.read(ms)
        gesture = vibration.read(ms, buttons.busy())
        if gesture:
            events.append(gesture)
        app.update(ms, events)

        if app.screen_on != screen_on:
            screen_on = app.screen_on
            if screen_on:
                screen.poweron()
            else:
                screen.poweroff()
        if app.needs_draw():
            app.draw(screen)
            screen.show()
        led.value(app.led_on)
        time.sleep_ms(5)


if __name__ == "__main__":
    run()
