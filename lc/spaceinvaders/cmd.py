import curses
import time
import sys


from views import VerticalStack
from sprites import Sprite, BANSHEE, CERBERUS, HYDRA, YETI


class App:

  INVADER_FREQ = 0.03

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

  def draw_invaders(self, step:int):
    self._invaders_zone.clear()
    hydra_row = Sprite.empty(height=5, width=1)
    for _ in range(8):
      hydra_row = hydra_row.rcat(HYDRA, pad=1)
    hydra_row = hydra_row.rcat(Sprite.empty(height=5, width=1))

    yeti_row = Sprite.empty(height=5, width=1)
    for _ in range(8):
      yeti_row = yeti_row.rcat(YETI, pad=1)
    yeti_row = yeti_row.rcat(Sprite.empty(height=5, width=1))

    dy, dx = self._step_to_dydx(step)
    for (i,row) in enumerate(hydra_row._arr):
      self._invaders_zone.addstr(1+i+dy,0+dx,row)
    for (i,row) in enumerate(yeti_row._arr):
      self._invaders_zone.addstr(7+i+dy,0+dx,row)
    self._invaders_zone.refresh()


  def _step_to_dydx(self, step):
    num_double_rows = step//60
    step = step%60
    if step < 30:
      return num_double_rows*2, step
    return 1+num_double_rows*2, 60-step

  def shutdown(self):
    # end application
    curses.nocbreak()
    self.stdscr.keypad(False)
    curses.echo()
    curses.endwin()




def main():
  try:
    with App() as a:
      a._feedback_zone.nodelay(True)
      step = 0
      a.draw_invaders(step=step)
      last_draw = time.time()
      while True:
        c = a._feedback_zone.getch()
        if c == -1:
          if time.time() > last_draw + a.INVADER_FREQ:
            step += 1
            a.draw_invaders(step=step)
            last_draw = time.time()
          continue
        if c == ord('q'):
          break  # Exit the while loop
  except Exception as ex:
    print(f"app saw exception: {ex}")
    sys.exit(1)
  sys.exit(0)


if __name__ == "__main__":
  main()
