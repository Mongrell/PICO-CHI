"""Turn the PNG files in art/sprites/ into src/ui/sprites.py.

Run on your PC from the repo root:
    pip install pillow
    python tools/png_to_sprites.py

File names decide the result:
    child_idle_0.png, child_idle_1.png  ->  SPRITES["child_idle"] with 2 frames
Light pixels are lit on the screen. Dark or transparent pixels are off.
"""
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "art" / "sprites"
TARGET = ROOT / "src" / "ui" / "sprites.py"


def pack(path):
    """Return (width, height, data), 8 pixels per byte, leftmost pixel first."""
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    stride = (width + 7) // 8
    data = bytearray(stride * height)
    for y in range(height):
        for x in range(width):
            r, g, b, a = image.getpixel((x, y))
            if a >= 128 and (r + g + b) / 3 >= 128:
                data[y * stride + x // 8] |= 0x80 >> (x % 8)
    return width, height, bytes(data)


def main():
    groups = {}
    for path in sorted(SOURCE.glob("*.png")):
        match = re.fullmatch(r"([a-z][a-z0-9_]*)_(\d+)", path.stem)
        if not match:
            raise SystemExit(f"Bad name: {path.name}. Use name_0.png, name_1.png")
        groups.setdefault(match[1], []).append((int(match[2]), path))
    if not groups:
        raise SystemExit(f"No PNG files found in {SOURCE}")

    total = 0
    lines = [
        "# Made by tools/png_to_sprites.py. Do not edit by hand.",
        "# name: (width, height, (frame 0, frame 1, ...)), format MONO_HLSB",
        "",
        "SPRITES = {",
    ]
    for name, found in sorted(groups.items()):
        found.sort()
        if [n for n, _ in found] != list(range(len(found))):
            raise SystemExit(f"{name}: frames must be numbered 0, 1, 2 with no gaps")
        frames = [pack(path) for _, path in found]
        if len({(w, h) for w, h, _ in frames}) != 1:
            raise SystemExit(f"{name}: all frames must be the same size")
        width, height, _ = frames[0]
        lines.append(f'    "{name}": ({width}, {height}, (')
        for _, _, data in frames:
            total += len(data)
            text = "".join(f"\\x{byte:02x}" for byte in data)
            lines.append(f'        b"{text}",')
        lines.append("    )),")
    lines.append("}")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text("\n".join(lines) + "\n")
    print(f"Wrote {len(groups)} sprites, {total} bytes of pixels, to {TARGET}")


if __name__ == "__main__":
    main()
