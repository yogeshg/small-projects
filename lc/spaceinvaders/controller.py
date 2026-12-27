from dataclasses import dataclass, field
import time
from typing import List


@dataclass
class Hostile:

    health: int
    start_y: int
    start_x: int
    height: int
    width: int


@dataclass
class Projectile:

    x: int
    dy: int


@dataclass
class Controller:
    step: int
    pos: int

    max_pos: int = 100
    min_pos: int = -100
    bullet_range: int = 100
    bullet_init: int = 0
    _hostiles: List[Hostile] = field(default_factory=list)
    _last_step: int = field(default_factory=time.time)
    _bullets: List[Projectile] = field(default_factory=list)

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
        self._bullets.append(Projectile(self.pos, self.bullet_init))

    def _step_bullets(self):
        for i in range(len(self._bullets)):
            self._bullets[i].dy -= 1
        while len(self._bullets) and self._bullets[0].dy <= -self.bullet_range:
            self._bullets.pop(0)

    def iter_bullets(self):
        for i in range(len(self._bullets)):
            yield (i, self._bullets[i].x, self._bullets[i].dy)

    def decrement_pos(self):
        self.pos -= 1
        if self.pos < self.min_pos:
            self.pos = self.min_pos

    def increment_pos(self):
        self.pos += 1
        if self.pos >= self.max_pos:
            self.pos = self.max_pos - 1
