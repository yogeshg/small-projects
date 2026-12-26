
import curses
from dataclasses import dataclass


@dataclass
class VerticalStack:

  width: int
  start_y: int
  start_x: int

  def __post_init__(self):
    self.height = 0
    self.stack = []

  def add(self, *, height: int, name: str):
    zone = curses.newwin(height, self.width, self.start_y+self.height, self.start_x)
    zone.box()
    zone.addstr(0, 2, name)
    zone.refresh()
    self.height += height
    self.stack.append(zone)

