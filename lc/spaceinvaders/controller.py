from dataclasses import dataclass, field
import time
from typing import List


@dataclass
class Controller:
    step: int
    pos: int

    max_pos: int = 100
    min_pos: int = -100
    bullet_range: int = 100
    bullet_init: int = 0
    _last_step: int = field(default_factory=time.time)
    _bullet_x: List[int] = field(default_factory=list)
    _bullet_dy: List[int] = field(default_factory=list)

    INVADER_FREQ = 0.1

    def maybe_step(self):
        now = time.time()
        if now > self._last_step + self.INVADER_FREQ:
            self.step += 1
            self._last_step = now
            self._step_bullets()
            return True
        return False

    def trigger_bullet(self):
        self._bullet_x.append(self.pos)
        self._bullet_dy.append(self.bullet_init)

    def _step_bullets(self):
        for i in range(len(self._bullet_x)):
            self._bullet_dy[i] -= 1
        while len(self._bullet_x) and self._bullet_dy[0] <= -self.bullet_range:
            self._bullet_x.pop(0)
            self._bullet_dy.pop(0)

    def iter_bullets(self):
        for i in range(len(self._bullet_x)):
            yield (i, self._bullet_x[i], self._bullet_dy[i])

    def decrement_pos(self):
        self.pos -= 1
        if self.pos < self.min_pos:
            self.pos = self.min_pos

    def increment_pos(self):
        self.pos += 1
        if self.pos >= self.max_pos:
            self.pos = self.max_pos - 1
