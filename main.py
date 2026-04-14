import pygame as pg
import sys
from settings import *
from map import *
from player import *
from raycasting import *
from object_renderer import *
from sprite_object import *
from object_handler import *
from weapon import *
from sound import *
from pathfinding import *


class Game:
    def __init__(self):
        pg.init()
        pg.mouse.set_visible(False)
        # ── fullscreen ──
        self.screen = pg.display.set_mode(RES, pg.FULLSCREEN)
        pg.event.set_grab(True)
        self.clock = pg.time.Clock()
        self.delta_time = 1
        self.global_trigger = False
        self.global_event = pg.USEREVENT + 0
        pg.time.set_timer(self.global_event, 40)

        self.level_index = 0
        self.paused = False

        # pause overlay (semi-transparent dark rect)
        self._pause_surf = pg.Surface(RES, pg.SRCALPHA)
        self._pause_surf.fill((0, 0, 0, 160))
        self._pause_font = pg.font.SysFont("arial", HEIGHT // 12, bold=True)
        self._small_font = pg.font.SysFont("arial", HEIGHT // 24, bold=True)

        self.new_game()

    # ── game lifecycle ─────────────────────────────────────────────────────────

    def new_game(self):
        self.map            = Map(self)
        self.player         = Player(self)
        self.object_renderer = ObjectRenderer(self)
        self.raycasting     = RayCasting(self)
        self.object_handler = ObjectHandler(self)
        self.weapon         = Weapon(self)
        self.sound          = Sound(self)
        self.pathfinding    = PathFinding(self)
        pg.mixer.music.play(-1)

    # ── main loop ──────────────────────────────────────────────────────────────

    def run(self):
        while True:
            self.check_events()
            if not self.paused:
                self.update()
                self.draw()
            else:
                self._draw_pause()

    # ── update / draw ──────────────────────────────────────────────────────────

    def update(self):
        self.player.update()
        self.raycasting.update()
        self.object_handler.update()
        self.weapon.update()
        pg.display.flip()
        self.delta_time = self.clock.tick(FPS)
        pg.display.set_caption(f'DOOM-style  |  FPS: {self.clock.get_fps():.0f}  |  '
                               f'Level {self.level_index + 1}')

    def draw(self):
        self.object_renderer.draw()
        self.weapon.draw()

    def _draw_pause(self):
        # keep the last rendered frame visible underneath
        self.screen.blit(self._pause_surf, (0, 0))

        title = self._pause_font.render("PAUSED", True, WHITE)
        hint  = self._small_font.render("Press  P  or  ESC  to resume", True, (200, 200, 200))
        quit_ = self._small_font.render("Press  Q  to quit", True, (200, 200, 200))

        cy = HALF_HEIGHT - title.get_height()
        self.screen.blit(title, (HALF_WIDTH - title.get_width() // 2, cy))
        self.screen.blit(hint,  (HALF_WIDTH - hint.get_width()  // 2, cy + title.get_height() + 20))
        self.screen.blit(quit_, (HALF_WIDTH - quit_.get_width() // 2, cy + title.get_height() + 60))

        pg.display.flip()
        self.clock.tick(30)

    # ── events ─────────────────────────────────────────────────────────────────

    def check_events(self):
        self.global_trigger = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit(); sys.exit()

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    if self.paused:
                        self.paused = False          # resume
                        pg.event.set_grab(True)
                        pg.mouse.set_visible(False)
                    else:
                        pg.quit(); sys.exit()        # quit when not paused

                elif event.key == pg.K_p:
                    self.paused = not self.paused
                    pg.event.set_grab(not self.paused)
                    pg.mouse.set_visible(self.paused)

                elif event.key == pg.K_q and self.paused:
                    pg.quit(); sys.exit()

            if event.type == self.global_event:
                self.global_trigger = True

            if not self.paused:
                self.player.single_fire_event(event)


if __name__ == '__main__':
    game = Game()
    game.run()
