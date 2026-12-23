"""Draw sprites from ui/sprites.py onto the screen."""
import framebuf

from ui.sprites import SPRITES

_cache = {}

# Swaps lit and unlit pixels, for a selected menu icon.
_invert = framebuf.FrameBuffer(bytearray(b"\x80"), 2, 1, framebuf.MONO_HLSB)


def size(name):
    """Return (width, height) of a sprite."""
    return SPRITES[name][0], SPRITES[name][1]


def _frame(name, number):
    key = (name, number)
    if key not in _cache:
        width, height, frames = SPRITES[name]
        # FrameBuffer needs a writable buffer, so copy the bytes once.
        _cache[key] = framebuf.FrameBuffer(
            bytearray(frames[number]), width, height, framebuf.MONO_HLSB
        )
    return _cache[key]


def sprite(screen, name, x, y, frame=0):
    """Draw a sprite. Unlit pixels are see-through."""
    screen.blit(_frame(name, frame % len(SPRITES[name][2])), x, y, 0)


def pet(screen, name, frame=0, centre_x=64, floor_y=63):
    """Draw a pet standing on the floor, centred on centre_x."""
    width, height = size(name)
    sprite(screen, name, centre_x - width // 2, floor_y - height, frame)


def icon(screen, name, slot, selected=False):
    """Draw a menu icon in the yellow band. Slots 0-5 run left to right."""
    x = 1 + slot * 18
    if selected:
        screen.fill_rect(x, 0, 16, 16, 1)
        screen.blit(_frame(name, 0), x + 3, 3, -1, _invert)
    else:
        sprite(screen, name, x + 3, 3)
