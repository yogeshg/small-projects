from dataclasses import dataclass, field
import time
from typing import List, Literal


@dataclass
class Point2D:

    y: int
    x: int

    def collides(self, other: "Point2D", size: "Size2D"):
        if not (other.y <= self.y < other.y + size.height):
            return False
        if not (other.x <= self.x < other.x + size.width):
            return False
        return True


@dataclass
class Size2D:

    height: int
    width: int


@dataclass
class Hostile(Point2D):

    kind: Literal["hydra", "yeti", "shield"]

    _STARTING_HEALTH = {"hydra": 20, "yeti": 20, "shield": 50}

    _HEIGHTS = {"hydra": 3, "yeti": 3, "shield": 3}

    _WIDTHS = {"hydra": 5, "yeti": 5, "shield": 5}

    def __post_init__(self):
        self.health = self._STARTING_HEALTH[self.kind]
        self.height = self._HEIGHTS[self.kind]
        self.width = self._WIDTHS[self.kind]
        self.reward = 0 if self.kind == "shield" else 1

    @property
    def moves(self):
        return self.kind != "shield"


@dataclass
class Projectile(Point2D):

    dy: int


@dataclass
class Controller:
    step: int
    pos: int

    score: int = 0
    max_pos: int = 100
    min_pos: int = -100
    bullet_start: int = 0
    bullet_dy: int = 1
    bullet_end: int = 100
    x_min: int = 0
    x_max: int = 200
    finish_y: int = 30
    _hostiles: List[Hostile] = field(default_factory=list)
    _last_step: float = field(default_factory=time.time)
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
            self.spawn_hostile("hydra", 0, i * 6)
        for i in range(8):
            self.spawn_hostile("yeti", 6, i * 6)
        for i in range(8):
            self.spawn_hostile("shield", 31, 2 + i * 10)

    @property
    def status(self) -> Literal["game_on", "won", "lost"]:
        if len(list(x for x in self._hostiles if x.kind != "shield")) == 0:
            return "won"
        for h in self._hostiles:
            if h.y + h.height == self.finish_y:
                return "lost"
        return "game_on"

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
            yield (
                i,
                h.kind,
                h.y,
                h.x,
                float(h.health) / Hostile._STARTING_HEALTH[h.kind],
            )

    def trigger_bullet(self):
        x = self.pos - self.min_pos + 1
        self._bullets.append(Projectile(x=x, y=self.bullet_start, dy=self.bullet_dy))

    def _step_bullets(self):
        for i, b in reversed(list(enumerate(self._bullets))):
            b.y += b.dy

            for j, h in enumerate(self._hostiles):
                if not b.collides(h, h):
                    continue
                h.health -= 1
                if h.health == 0:
                    self.score += h.reward
                    self._hostiles.pop(j)
                    # TODO: while coming from the side, the last bullet
                    # does not seem to get popped, investigate that case
                self._bullets.pop(i)
                break

        while len(self._bullets) and self._bullets[0].y == self.bullet_end:
            self._bullets.pop(0)

    def iter_bullets(self):
        for i in range(len(self._bullets)):
            yield (i, self._bullets[i].y, self._bullets[i].x)

    def decrement_pos(self):
        self.pos -= 1
        if self.pos < self.min_pos:
            self.pos = self.min_pos

    def increment_pos(self):
        self.pos += 1
        if self.pos >= self.max_pos:
            self.pos = self.max_pos - 1
