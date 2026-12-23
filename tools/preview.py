"""Play PICO-CHI in a window on your PC, without the Pico.

Run from the repo root:
    python tools/preview.py            carry on with the saved pet
    python tools/preview.py --new      start with a new egg
    python tools/preview.py --fast     1 second is 1 game minute

Keys: A, B, C are the buttons. K knocks, S shakes, F switches fast mode.
The preview has its own save file, so it never touches the one on the Pico.
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools" / "pc")]

import config  # noqa: E402
import framebuf  # noqa: E402
from game.save import SaveFile  # noqa: E402
from ui.app import App  # noqa: E402

SCALE = 6
YELLOW = bytes((255, 208, 50))
BLUE = bytes((96, 200, 255))
OFF = bytes((5, 7, 12))
KEYS = {"a": "a", "b": "b", "c": "c", "k": "tap", "s": "shake"}
CONTROLS = (("A  next", "a"), ("B  confirm", "b"), ("C  back", "c"),
            ("K  knock", "tap"), ("S  shake", "shake"))


class PreviewScreen(framebuf.FrameBuffer):
    def __init__(self):
        super().__init__(bytearray(1024), 128, 64, framebuf.MONO_HLSB)

    def to_ppm(self, lit=True):
        """The picture as PPM, a simple format that tkinter can show."""
        rows = []
        for y in range(64):
            on = YELLOW if y < 16 else BLUE
            rows.append(b"".join(on if lit and self.pixel(x, y) else OFF for x in range(128)))
        return b"P6 128 64 255 " + b"".join(rows)


class Window:
    def __init__(self, app):
        import tkinter as tk

        self.app = app
        self.tk = tk
        self.screen = PreviewScreen()
        self.events = []
        self.was_on = True

        self.root = tk.Tk()
        self.root.title("PICO-CHI preview")
        self.root.configure(bg="#20242c", padx=16, pady=16)
        self.root.resizable(False, False)
        self.picture = tk.Label(self.root, bd=0)
        self.picture.pack()
        row = tk.Frame(self.root, bg="#20242c")
        row.pack(pady=(12, 0))
        for label, event in CONTROLS:
            tk.Button(
                row, text=label, takefocus=0,
                command=lambda event=event: self.events.append(event),
            ).pack(side="left", padx=4)
        self.note = tk.Label(self.root, bg="#20242c", fg="#ffffff")
        self.note.pack(pady=(10, 0))

        self.root.bind("<Key>", self.on_key)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.before = time.monotonic()
        self.show()
        self.tick()

    def on_key(self, key):
        name = key.keysym.lower()
        if name in KEYS:
            self.events.append(KEYS[name])
        elif name == "f":
            fast = self.app.speed == config.DEBUG_SPEED
            self.app.speed = config.NORMAL_SPEED if fast else config.DEBUG_SPEED

    def tick(self):
        now = time.monotonic()
        ms = int((now - self.before) * 1000)
        self.before += ms / 1000
        events, self.events = self.events, []
        # After the laptop has slept, carry on from where the game was.
        self.app.update(min(ms, 1000), events)

        if self.app.needs_draw():
            self.app.draw(self.screen)
            self.show()
        if self.app.screen_on != self.was_on:
            self.was_on = self.app.screen_on
            self.show()
        led = "on" if self.app.led_on else "off"
        speed = "fast (1 s = 1 min)" if self.app.speed != 1 else "normal"
        self.note.configure(text=f"LED: {led}     Speed: {speed}, F to switch")
        self.root.after(20, self.tick)

    def show(self):
        small = self.tk.PhotoImage(data=self.screen.to_ppm(self.app.screen_on), format="PPM")
        self.image = small.zoom(SCALE)  # keep a reference, or it disappears
        self.picture.configure(image=self.image)

    def close(self):
        self.app.save_now()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="Play PICO-CHI on a PC.")
    parser.add_argument("--new", action="store_true", help="start with a new egg")
    parser.add_argument("--fast", action="store_true", help="1 second is 1 game minute")
    options = parser.parse_args()

    app = App(
        SaveFile(str(ROOT / "preview_save.json")),
        config.DEBUG_SPEED if options.fast else config.NORMAL_SPEED,
    )
    if options.new:
        app.new_egg()
    Window(app).root.mainloop()


if __name__ == "__main__":
    main()
