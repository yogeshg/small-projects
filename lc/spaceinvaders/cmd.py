import curses
import sys
from dataclasses import dataclass
import traceback

from views import VerticalStack, draw
from sprites import Sprite, BANSHEE, CERBERUS, HYDRA, YETI, PLAYER, SHIELD
from controller import Controller


@dataclass
class App:

    ct: Controller

    def __enter__(self):
        self.startup()
        self.start_zones()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.shutdown()

    def startup(self):
        # init application
        self.stdscr = curses.initscr()
        curses.noecho()  # turn off automatic echoing of keys to the screen
        curses.cbreak()  # react to keys instantly, without requiring the Enter key to be pressed
        self.stdscr.keypad(True)  # handle cursor keys or navigation keys
        curses.curs_set(0)  # Set the cursor state to invisible (0)

    def start_zones(self):
        self.H, self.W = 40, 80
        self.APP_Y, self.APP_X = curses.LINES, curses.COLS
        if self.APP_Y < self.H or self.APP_X < self.W:
            e = f"Cannot start app without at least {self.H}x{self.W}, found {self.APP_Y}x{self.APP_X}"
            raise ValueError(e)

        max_pos = self.W - PLAYER.width
        min_pos = (0 - max_pos) // 2
        max_pos = (max_pos) // 2
        self.ct.max_pos = max_pos
        self.ct.min_pos = min_pos
        self.ct.bullet_range = self.H - 2
        self.ct.bullet_init = -2

        vstack = VerticalStack(width=self.W, start_y=0, start_x=0)
        vstack.add(height=2, name="feedback zone")
        vstack.add(height=30, name="invader zone")
        vstack.add(height=4, name="shield zone")
        vstack.add(height=3, name="player zone")

        (
            self._feedback_zone,
            self._invaders_zone,
            self._shield_zone,
            self._player_zone,
        ) = vstack.stack

        self._bullets_zone = curses.newwin(self.H, self.W, 0, 0)

    def render(self):
        self.draw_feedback()
        self.draw_invaders()
        self.draw_shield()
        self.draw_player()
        self.draw_bullets()
        self._feedback_zone.refresh()
        self._invaders_zone.refresh()
        self._shield_zone.refresh()
        self._player_zone.refresh()

    def draw_bullets(self):
        self._bullets_zone.clear()
        for _, x, dy in self.ct.iter_bullets():
            self._bullets_zone.addstr(self.H + dy - 1, x - self.ct.min_pos, ".")
        self._bullets_zone.overlay(self._feedback_zone)
        self._bullets_zone.overlay(self._invaders_zone)
        self._bullets_zone.overlay(self._shield_zone)
        self._bullets_zone.overlay(self._player_zone)

    def draw_player(self):
        self._player_zone.clear()
        draw(PLAYER, self._player_zone, 0, self.ct.pos - self.ct.min_pos)

    def draw_shield(self):
        self._shield_zone.clear()
        num_shields = self.W // (2 * SHIELD.width)
        shield_row = SHIELD
        for _ in range(num_shields - 1):
            shield_row = shield_row.rcat(SHIELD.lpad(SHIELD.width - 1))
        shield_row = shield_row.lpad((self.W - shield_row.width) // 2)
        shield_row = shield_row.rpad(self.W - shield_row.width)
        draw(shield_row, self._shield_zone, 0, 0)

    def draw_invaders(self):
        self._invaders_zone.clear()
        hydra_row = Sprite.empty(height=5, width=1)
        for _ in range(8):
            hydra_row = hydra_row.rcat(HYDRA, pad=1)
        hydra_row = hydra_row.rcat(Sprite.empty(height=5, width=1))

        yeti_row = Sprite.empty(height=5, width=1)
        for _ in range(8):
            yeti_row = yeti_row.rcat(YETI, pad=1)
        yeti_row = yeti_row.rcat(Sprite.empty(height=5, width=1))

        dy, dx = self._step_to_dydx(self.ct.step)
        draw(hydra_row, self._invaders_zone, 1 + dy, dx)
        draw(yeti_row, self._invaders_zone, 7 + dy, dx)

    def draw_feedback(self):
        y = self.W - 10
        self._feedback_zone.addstr(0, y, f"{self.ct.step:10}")

    def _step_to_dydx(self, step):
        num_double_rows = step // 60
        step = step % 60
        if step < 30:
            return num_double_rows * 2, step
        return 1 + num_double_rows * 2, 60 - step

    def shutdown(self):
        # end application
        curses.nocbreak()
        self.stdscr.keypad(False)
        curses.echo()
        curses.endwin()


def main():
    ct = Controller(step=0, pos=0)
    try:
        with App(ct=ct) as a:
            a._feedback_zone.nodelay(True)
            a.render()
            while True:
                input_char = a._feedback_zone.getch()
                stepped = ct.maybe_step()
                if input_char == ord("a"):
                    ct.decrement_pos()
                elif input_char == ord("d"):
                    ct.increment_pos()
                elif input_char == ord(" "):
                    ct.trigger_bullet()
                elif stepped:
                    pass
                elif input_char == ord("q"):
                    break  # Exit the while loop
                else:  # no useful input_char or time step
                    continue  # do not process further
                a.render()
    except Exception as ex:
        print(f"app saw exception: {ex}")
        traceback.print_exc()
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
