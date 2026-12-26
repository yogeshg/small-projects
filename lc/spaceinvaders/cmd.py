import curses
import time
import sys


from views import VerticalStack
from sprites import Sprite, BANSHEE, CERBERUS, HYDRA, YETI


class App:

  def __enter__(self):
    self.startup()
    self.start_zones()
    return self

  def __exit__(self, exc_type, exc_value, traceback):
    self.shutdown()

  def startup(self):
    # init application
    self.stdscr = curses.initscr()
    curses.noecho() # turn off automatic echoing of keys to the screen
    curses.cbreak() # react to keys instantly, without requiring the Enter key to be pressed
    self.stdscr.keypad(True) # handle cursor keys or navigation keys


  def start_zones(self):
    self.H, self.W = 40, 80
    self.APP_Y, self.APP_X = curses.LINES, curses.COLS
    if self.APP_Y < self.H or self.APP_X < self.W:
      raise ValueError(f"Cannot start app without at least {self.H}x{self.W}, found {self.APP_Y}x{self.APP_X}")

    vstack = VerticalStack(width=self.W, start_y=0, start_x=0)
    vstack.add(height=2, name="feedback zone")
    vstack.add(height=30, name="invader zone")
    vstack.add(height=4, name="shield zone")
    vstack.add(height=3, name="player zone")


    self._feedback_zone, self._invaders_zone, self._shield_zone, self._player_zone = vstack.stack

    hydra_row = Sprite.empty(height=5, width=1)
    for _ in range(8):
      hydra_row = hydra_row.rcat(HYDRA, pad=1)
    hydra_row = hydra_row.rcat(Sprite.empty(height=5, width=1))

    yeti_row = Sprite.empty(height=5, width=1)
    for _ in range(8):
      yeti_row = yeti_row.rcat(YETI, pad=1)
    yeti_row = yeti_row.rcat(Sprite.empty(height=5, width=1))

    for (i,row) in enumerate(hydra_row._arr):
      self._invaders_zone.addstr(1+i,0,row)
    for (i,row) in enumerate(yeti_row._arr):
      self._invaders_zone.addstr(7+i,0,row)
    self._invaders_zone.refresh()

  def shutdown(self):
    # end application
    curses.nocbreak()
    self.stdscr.keypad(False)
    curses.echo()
    curses.endwin()


def main():
  try:
    with App() as a:
      while True:
        # time.sleep(1)
        c = a._feedback_zone.getkey()
        if c == 'q':
          break  # Exit the while loop
  except Exception as ex:
    print(f"app saw exception: {ex}")
    sys.exit(1)
  sys.exit(0)


if __name__ == "__main__":
  main()
