"""The mini-game Don't Wake the Baby: hold still until the time runs out."""
import config

PLAYING = "playing"
WON = "won"
LOST = "lost"


class StillGame:
    def __init__(self):
        self.elapsed_ms = 0
        self.state = PLAYING

    @property
    def seconds_left(self):
        left = max(0, config.STILL_GAME_MS - self.elapsed_ms)
        return (left + 999) // 1000

    def update(self, ms):
        if self.state != PLAYING:
            return
        self.elapsed_ms += ms
        if self.elapsed_ms >= config.STILL_GAME_MS:
            self.state = WON

    def moved(self):
        """Any knock, shake or button press while playing."""
        if self.state == PLAYING and self.elapsed_ms >= config.STILL_GAME_GRACE_MS:
            self.state = LOST
