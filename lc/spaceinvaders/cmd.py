import curses
import sys
import traceback
from dataclasses import dataclass
from typing import ClassVar

from controller import Controller
from sprites import (
    HYDRA,
    HYDRA_BY_HEALTH,
    PLAYER,
    SHIELD,
    SHIELD_BY_HEALTH,
    YETI,
    YETI_BY_HEALTH,
)
from views import VerticalStack, draw


@dataclass
class App:

    ct: Controller

    _SPRITES: ClassVar[dict] = {"hydra": HYDRA, "yeti": YETI, "shield": SHIELD}
    _SPRITES_BY_HEALTH: ClassVar[dict] = {
        "hydra": HYDRA_BY_HEALTH,
        "yeti": YETI_BY_HEALTH,
        "shield": SHIELD_BY_HEALTH,
    }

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
        curses.start_color()
        curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLUE)
        curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_YELLOW)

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
        self.ct.bullet_start = self.H - 4
        self.ct.bullet_dy = -1
        self.ct.bullet_end = 1

        self.ct.x_min = 0
        self.ct.x_max = self.W
        self.ct.finish_y = 30 - 1

        vstack = VerticalStack(width=self.W, start_y=0, start_x=0)
        vstack.add(height=2, name="feedback zone")
        vstack.add(height=34, name="invader zone")
        vstack.add(height=3, name="player zone")

        (
            self._feedback_zone,
            self._invaders_zone,
            self._player_zone,
        ) = vstack.stack
        self._feedback_zone.bkgd(" ", curses.color_pair(3))
        self._feedback_zone.refresh()
        self._invaders_zone.bkgd(" ", curses.color_pair(2))
        self._player_zone.bkgd(" ", curses.color_pair(2))

        self._bullets_zone = curses.newwin(self.H, self.W, 0, 0)

    def render(self):
        self.draw_feedback()
        self.draw_invaders()
        self.draw_player()
        self.draw_bullets()
        self._feedback_zone.refresh()
        self._invaders_zone.refresh()
        self._player_zone.refresh()
        self.stdscr.refresh()

    def draw_bullets(self):
        self._bullets_zone.clear()
        for _, y, x in self.ct.iter_bullets():
            self._bullets_zone.addstr(y, x, ".")
        self._bullets_zone.overlay(self._feedback_zone)
        self._bullets_zone.overlay(self._invaders_zone)
        self._bullets_zone.overlay(self._player_zone)

    def draw_player(self):
        self._player_zone.clear()
        draw(PLAYER, self._player_zone, 0, self.ct.pos - self.ct.min_pos)

    def draw_invaders(self):
        self._invaders_zone.clear()
        for i, kind, y, x, pct in self.ct.iter_hostiles():
            idx = int((1 - pct) * len(self._SPRITES_BY_HEALTH[kind]))
            sprite = self._SPRITES_BY_HEALTH[kind][idx]
            draw(sprite, self._invaders_zone, y, x)

    def draw_feedback(self):
        y = self.W // 4
        message = f"score: {self.ct.score:4}"
        message = f"{message:>{self.W//2}}"
        self._feedback_zone.addstr(0, y, message)

    def shutdown(self):
        # end application
        curses.nocbreak()
        self.stdscr.keypad(False)
        curses.echo()
        curses.endwin()


def main():
    ct = Controller(step=0, pos=0)
    ct.init_hostiles()
    try:
        with App(ct=ct) as a:
            a._feedback_zone.nodelay(True)
            a.render()
            while True:
                input_char = a._feedback_zone.getch()
                game_on = ct.status == "game_on"
                stepped = ct.maybe_step() if game_on else False
                if input_char == ord("q"):
                    break  # Exit the while loop
                elif not game_on:
                    message = f"{ct.status:^{a.W//2}}".upper()
                    attrs = curses.A_BLINK | curses.A_BOLD
                    a._feedback_zone.addstr(1, a.W // 4, message, attrs)
                    a._feedback_zone.refresh()
                elif input_char == ord("a"):
                    ct.decrement_pos()
                elif input_char == ord("d"):
                    ct.increment_pos()
                elif game_on and input_char == ord(" "):
                    ct.trigger_bullet()
                elif stepped:
                    pass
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
