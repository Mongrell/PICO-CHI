"""The 128x64 yellow and blue OLED screen.

Needs the ssd1306 driver on the Pico. Install it once, with the Pico plugged in
and MicroPico disconnected:
    pip install mpremote
    mpremote mip install ssd1306
"""
import config

WIDTH = 128
HEIGHT = 64
ADDRESSES = (0x3C, 0x3D)


def open_bus():
    from machine import I2C, Pin

    return I2C(0, sda=Pin(config.PIN_SDA), scl=Pin(config.PIN_SCL), freq=400_000)


def open_screen():
    """Return the screen. Raises OSError with a hint if it does not answer."""
    import ssd1306

    bus = open_bus()
    found = bus.scan()
    for address in ADDRESSES:
        if address in found:
            return ssd1306.SSD1306_I2C(WIDTH, HEIGHT, bus, addr=address)
    raise OSError("No screen found. Check GND, 3V3, SDA and SCL. Scan: " + str(found))
