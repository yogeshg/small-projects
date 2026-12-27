from dataclasses import dataclass, field
import time
from typing import List, Tuple

@dataclass
class Controller:
    step: int
    pos: int

    max_pos: int = 100
    min_pos: int = -100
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
        self._bullet_dy.append(0)

    def _step_bullets(self):
        for i in range(len(self._bullet_x)):
            self._bullet_dy[i] -= 1
        while len(self._bullet_x) and self._bullet_dy[0] < -80:
            self._bullet_x.pop(0)
            self._bullet_dy.pop(0)

    def iter_bullets(self):
        for i in range(len(self._bullet_x)):
            yield (i, self._bullet_x[i], self._bullet_dy[i])

    def move_player_left(self):
        self.pos -= 1
        if self.pos < self.min_pos:
            self.pos = self.min_pos

    def move_player_right(self):
        self.pos += 1
        if self.pos > self.max_pos:
            self.pos = self.max_pos
