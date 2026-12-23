"""The three push buttons.

Metal contacts bounce, so one press looks like several. A change only counts
once it has been steady for a moment.
"""
import config


class Button:
    """The logic for one button. No hardware, so it is tested on the PC."""

    def __init__(self, name):
        self.name = name
        self.down = False
        self._changing_ms = 0
        self._held_ms = 0
        self._long_sent = False

    def update(self, ms, pressed):
        """Return "a" on a press, "a_long" if it is then held, otherwise None."""
        if pressed != self.down:
            self._changing_ms += ms
            if self._changing_ms < config.BUTTON_DEBOUNCE_MS:
                return None
            self.down = pressed
            self._changing_ms = 0
            self._held_ms = 0
            self._long_sent = False
            return self.name if pressed else None

        self._changing_ms = 0
        if self.down and not self._long_sent:
            self._held_ms += ms
            if self._held_ms >= config.BUTTON_LONG_MS:
                self._long_sent = True
                return self.name + "_long"
        return None


class Buttons:
    """All three buttons, wired from their pin to GND."""

    def __init__(self):
        from machine import Pin

        pins = (
            ("a", config.PIN_BUTTON_A),
            ("b", config.PIN_BUTTON_B),
            ("c", config.PIN_BUTTON_C),
        )
        self._buttons = [
            (Button(name), Pin(number, Pin.IN, Pin.PULL_UP)) for name, number in pins
        ]

    def is_down(self, name):
        """The raw state right now, for checking a button at power-on."""
        for button, pin in self._buttons:
            if button.name == name:
                return pin.value() == 0
        return False

    def busy(self):
        """True while any button is touched, even before it counts as a press."""
        return any(pin.value() == 0 or button.down for button, pin in self._buttons)

    def read(self, ms):
        """Return the events since the last call, such as ["a"]."""
        events = []
        for button, pin in self._buttons:
            event = button.update(ms, pin.value() == 0)
            if event:
                events.append(event)
        return events
