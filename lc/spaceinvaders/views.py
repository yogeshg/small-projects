import curses
from dataclasses import dataclass
from typing import List

from sprites import Sprite


@dataclass
class VerticalStack:

    width: int
    start_y: int
    start_x: int

    def __post_init__(self):
        self.height = 0
        self.stack: List[curses.window] = []

    def add(self, *, height: int, name: str):
        zone = curses.newwin(
            height, self.width, self.start_y + self.height, self.start_x
        )
        zone.box()
        zone.refresh()
        self.height += height
        self.stack.append(zone)


def draw(sprite: Sprite, window: curses.window, y: int, x: int):
    for i, row in enumerate(sprite._arr):
        window.addstr(y + i, x, row)
