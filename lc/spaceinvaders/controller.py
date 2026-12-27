from dataclasses import dataclass
import time

@dataclass
class Controller:
    step: int
    pos: int

    _last_step: int = None
    INVADER_FREQ = 0.1

    def __post_init__(self):
        self._last_step = time.time()

    def maybe_step(self):
        now = time.time()
        if now > self._last_step + self.INVADER_FREQ:
            self.step += 1
            self._last_step = now
            return True
        return False
