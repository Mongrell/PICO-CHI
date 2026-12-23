"""The vibration sensor: turns raw pulses into "tap" and "shake".

A knock gives a short burst of pulses and a shake gives a long one. The limits
are in config.py and must come from src/measure_sensor.py.
"""
import config


class Gestures:
    """The logic. No hardware, so it is tested on the PC."""

    def __init__(self):
        self._pulses = 0
        self._length_ms = 0
        self._quiet_ms = 0
        self._ignore_ms = 0
        self._shaken = False

    def update(self, ms, pulses, button_busy=False):
        """Give the pulses since the last call. Returns "tap", "shake" or None."""
        if button_busy:
            # Pressing a button shakes the breadboard. Forget what was felt.
            self._ignore_ms = config.SENSOR_IGNORE_AFTER_BUTTON_MS
            self._reset()
            return None
        if self._ignore_ms > 0:
            self._ignore_ms -= ms
            return None

        if pulses:
            if self._pulses:
                self._length_ms += self._quiet_ms + ms
            self._pulses += pulses
            self._quiet_ms = 0
            long_enough = self._length_ms >= config.SHAKE_MIN_MS
            if not self._shaken and (long_enough or self._pulses >= config.SHAKE_MIN_PULSES):
                self._shaken = True  # tell it once, then wait until it stops
                return "shake"
            return None

        if not self._pulses:
            return None
        self._quiet_ms += ms
        if self._quiet_ms < config.SENSOR_QUIET_MS:
            return None
        was_tap = not self._shaken and self._pulses >= config.TAP_MIN_PULSES
        self._reset()
        return "tap" if was_tap else None

    def _reset(self):
        self._pulses = 0
        self._length_ms = 0
        self._quiet_ms = 0
        self._shaken = False


class PulseCounter:
    """Counts pulses in the background, so none are missed while drawing."""

    def __init__(self):
        from machine import Pin

        self._count = 0
        self._taken = 0
        self.pin = Pin(config.PIN_VIBRATION, Pin.IN)
        # One edge per pulse, whether the module rests high or low.
        self.pin.irq(handler=self._on_pulse, trigger=Pin.IRQ_RISING)

    def _on_pulse(self, pin):
        # An interrupt: only count here, nothing else.
        self._count = (self._count + 1) & 0xFFFF

    def take(self):
        """Return how many pulses came since the last call."""
        count = self._count
        new = (count - self._taken) & 0xFFFF
        self._taken = count
        return new


class Vibration:
    def __init__(self):
        self._pulses = PulseCounter()
        self._gestures = Gestures()

    def read(self, ms, button_busy=False):
        """Return "tap", "shake" or None."""
        return self._gestures.update(ms, self._pulses.take(), button_busy)
