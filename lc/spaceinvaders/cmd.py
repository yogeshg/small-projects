import curses
import time
import sys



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
    self._FEEDBACK_H = 2
    self._INVADER_H = 30
    self._SHIELD_H = 4
    self._PLAYER_H = 4
    self.APP_Y, self.APP_X = curses.LINES, curses.COLS
    if self.APP_Y < self.H or self.APP_X < self.W:
      raise ValueError(f"Cannot start app without at least {self.H}x{self.W}, found {self.APP_Y}x{self.APP_X}")

    self._feedback_zone = curses.newwin(self._FEEDBACK_H, self.W, 0, 0)
    self._invaders_zone = curses.newwin(self._INVADER_H, self.W, self._FEEDBACK_H, 0)
    self._shield_zone = curses.newwin(self._SHIELD_H, self.W, self._FEEDBACK_H+self._INVADER_H, 0)
    self._player_zone = curses.newwin(self._PLAYER_H, self.W, self._FEEDBACK_H+self._INVADER_H+self._SHIELD_H, 0)
    self._input_zone = curses.newwin(0, self.W, self._FEEDBACK_H+self._INVADER_H+self._SHIELD_H+self._PLAYER_H, 0)
    self._feedback_zone.box()
    self._invaders_zone.box()
    self._shield_zone.box()
    self._player_zone.box()
    self._feedback_zone.addstr(0,0,"feedback zone")
    self._invaders_zone.addstr(0,0,"invaders zone")
    self._shield_zone.addstr(0,0,"shield zone")
    self._player_zone.addstr(0,0,"player zone")
    self._feedback_zone.refresh()
    self._invaders_zone.refresh()
    self._shield_zone.refresh()
    self._player_zone.refresh()
    self._input_zone.refresh()

    # self.stdscr.addstr(0, 0, "welcome")
    # self.stdscr.refresh()

  def shutdown(self):
    # end application
    # time.sleep(3)
    curses.nocbreak()
    self.stdscr.keypad(False)
    curses.echo()
    curses.endwin()


def main():
  try:
    with App() as a:
      while True:
        # time.sleep(1)
        c = a._input_zone.getkey()
        if c == 'q':
          break  # Exit the while loop
  except Exception as ex:
    print(f"app saw exception: {ex}")
    sys.exit(1)
  sys.exit(0)


if __name__ == "__main__":
  main()
