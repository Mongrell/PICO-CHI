"""Measure what the vibration sensor feels, to set the limits in config.py.

Run this from VS Code. Do each movement about ten times and note the numbers:
a gentle knock, knock-knock, a shake, a button press, typing nearby.

    pulses   goes with TAP_MIN_PULSES and SHAKE_MIN_PULSES
    length   goes with SHAKE_MIN_MS

If typing nearby shows up, turn the small screw on the sensor, if it has one.
Stop with Ctrl+C.
"""
import time

import config
from hw.vibration import PulseCounter


def run():
    counter = PulseCounter()
    time.sleep_ms(500)
    counter.take()
    level = counter.pin.value()
    print("Resting level:", "high (1)" if level else "low (0)", "- keep still while reading")
    print("Write this in CLAUDE.md, then start moving.")

    pulses = 0
    first = last = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        new = counter.take()
        if new:
            if not pulses:
                first = now
            pulses += new
            last = now
        elif pulses and time.ticks_diff(now, last) >= config.SENSOR_QUIET_MS:
            print("pulses", pulses, " length", time.ticks_diff(last, first), "ms")
            pulses = 0
        time.sleep_ms(2)


run()
