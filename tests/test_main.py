"""Run src/main.py against pretend hardware, to catch simple mistakes."""
import runpy
import sys
import time
import types
from pathlib import Path

import config
import framebuf
import pytest

SRC = Path(__file__).resolve().parent.parent / "src"


class Stop(Exception):
    pass


@pytest.fixture
def pico(monkeypatch, tmp_path):
    """A pretend Pico. Set `held` to press buttons and `loops` to stop later."""
    state = types.SimpleNamespace(now=0, held=set(), loops=100, shown=0, found=[0x3C])

    class Pin:
        IN, OUT, PULL_UP, IRQ_RISING = range(4)

        def __init__(self, number, *_):
            self.number = number

        def value(self, *_):
            return 0 if self.number in state.held else 1

        def irq(self, **_):
            pass

        on = off = toggle = lambda self: None

    class I2C:
        def __init__(self, *_, **__):
            pass

        def scan(self):
            return state.found

    class Oled(framebuf.FrameBuffer):
        def __init__(self, width, height, bus, addr):
            super().__init__(bytearray(1024), width, height, framebuf.MONO_HLSB)

        def show(self):
            state.shown += 1

    def sleep_ms(ms):
        state.now += ms
        state.loops -= 1
        if state.loops < 0:
            raise Stop

    monkeypatch.setitem(sys.modules, "machine", types.SimpleNamespace(Pin=Pin, I2C=I2C))
    monkeypatch.setitem(sys.modules, "ssd1306", types.SimpleNamespace(SSD1306_I2C=Oled))
    monkeypatch.setattr(time, "ticks_ms", lambda: state.now, raising=False)
    monkeypatch.setattr(time, "ticks_diff", lambda a, b: a - b, raising=False)
    monkeypatch.setattr(time, "sleep_ms", sleep_ms, raising=False)
    monkeypatch.chdir(tmp_path)
    return state


def start(script="main.py"):
    runpy.run_path(str(SRC / script), run_name="__main__")


def test_the_game_starts_and_draws(pico):
    with pytest.raises(Stop):
        start()
    assert pico.shown >= 1


def test_holding_c_skips_the_game(pico):
    pico.held.add(config.PIN_BUTTON_C)
    start()
    assert pico.shown == 0


def test_a_missing_screen_gives_a_hint(pico):
    pico.found = []
    with pytest.raises(OSError, match="No screen found"):
        start()


def test_check_hardware_reports_the_screen_and_buttons(pico, capsys):
    pico.held.add(config.PIN_BUTTON_A)
    with pytest.raises(Stop):
        start("check_hardware.py")
    printed = capsys.readouterr().out
    assert "Screen: OK" in printed
    assert "a 1" in printed


def test_measure_sensor_reports_the_resting_level(pico, capsys):
    with pytest.raises(Stop):
        start("measure_sensor.py")
    assert "Resting level: high (1)" in capsys.readouterr().out
