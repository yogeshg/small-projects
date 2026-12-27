from dataclasses import dataclass, field
import time
from typing import List, Literal


@dataclass
class Hostile:

    kind: Literal["hydra", "yeti", "shield"]
    y: int
    x: int

    _STARTING_HEALTH = {"hydra": 3, "yeti": 3, "shield": 10}

    _HEIGHTS = {"hydra": 5, "yeti": 5, "shield": 3}

    _WIDTHS = {"hydra": 5, "yeti": 5, "shield": 5}

    def __post_init__(self):
        self.health = self._STARTING_HEALTH[self.kind]
        self.height = self._HEIGHTS[self.kind]
        self.width = self._WIDTHS[self.kind]

    @property
    def moves(self):
        return self.kind != "shield"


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
            self._step_hostiles()
            return True
        return False

    def init_hostiles(self):
        for i in range(8):
            self.spawn_hostile("hydra", 2, i * 6)
        for i in range(8):
            self.spawn_hostile("yeti", 8, i * 6)
        for i in range(8):
            self.spawn_hostile("shield", 31, 2 + i * 10)

    def spawn_hostile(self, kind: Literal["hydra", "yeti", "shield"], start_y, start_x):
        h = Hostile(kind=kind, y=start_y, x=start_x)
        self._hostiles.append(h)

    def _step_hostiles(self):
        delta = 31
        deltaplus1 = 32
        deltaplus2 = 33
        twodelta = 62
        twodeltaplus2 = 64

        step = (self.step - 1) % twodeltaplus2
        step += 1
        if 0 <= step < deltaplus1:
            dx, dy = 1, 0
        elif step in (deltaplus1, twodeltaplus2):
            dx, dy = 0, 1
        elif deltaplus2 <= step < twodeltaplus2:
            dx, dy = -1, 0
        else:
            raise RuntimeError(f"invalid step: {step}")
        for h in self._hostiles:
            if not h.moves:
                continue
            h.x += dx
            h.y += dy

    def iter_hostiles(self):
        for i in range(len(self._hostiles)):
            h = self._hostiles[i]
            yield (i, h.kind, h.y, h.x)

    def trigger_bullet(self):
        self._bullets.append(Projectile(self.pos, self.bullet_init))

    def _step_bullets(self):
        for i in range(len(self._bullets)):
            self._bullets[i].dy -= 1
        while len(self._bullets) and self._bullets[0].dy <= -self.bullet_range:
            self._bullets.pop(0)
        # TODO: detect collisions with bbox of hostiles
        # pop projectiles, decrease health and may be pop hostiles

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
