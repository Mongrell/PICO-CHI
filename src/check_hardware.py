"""Check the wiring. Run this from VS Code before starting the game.

It looks for the screen, draws a test picture, then prints every button press,
knock and shake. Stop it with Ctrl+C.
"""
import time

from hw.buttons import Buttons
from hw.screen import open_bus, open_screen
from hw.vibration import Vibration
from machine import Pin


def test_picture(screen):
    screen.fill(0)
    screen.text("YELLOW BAND", 20, 4)
    screen.rect(0, 16, 128, 48, 1)  # should sit exactly inside the blue area
    screen.text("BLUE AREA", 28, 36)
    screen.show()


def run():
    led = Pin("LED", Pin.OUT)
    led.on()
    print("I2C scan:", [hex(address) for address in open_bus().scan()])
    try:
        test_picture(open_screen())
        print("Screen: OK. The top text should be yellow and the box all blue.")
    except (OSError, ImportError) as problem:
        print("Screen:", problem)

    buttons = Buttons()
    vibration = Vibration()
    counts = {}
    print("Now press buttons, knock and shake.")
    before = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        ms = time.ticks_diff(now, before)
        before = now
        events = buttons.read(ms)
        gesture = vibration.read(ms, buttons.busy())
        if gesture:
            events.append(gesture)
        for event in events:
            counts[event] = counts.get(event, 0) + 1
            print(event, counts[event])
            led.toggle()
        time.sleep_ms(5)


run()
