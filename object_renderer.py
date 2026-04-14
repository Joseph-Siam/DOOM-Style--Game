import pygame as pg
from settings import *
from map import LEVELS


class ObjectRenderer:
    def __init__(self, game):
        self.game   = game
        self.screen = game.screen
        self.wall_textures = self.load_wall_textures()
        self.sky_image  = self.get_texture('resources/textures/sky.png', (WIDTH, HALF_HEIGHT))
        self.sky_offset = 0
        self.blood_screen    = self.get_texture('resources/textures/blood_screen.png', RES)
        self.game_over_image = self.get_texture('resources/textures/game_over.png', RES)
        self.win_image       = self.get_texture('resources/textures/win.png', RES)

        self.digit_size   = max(60, HEIGHT // 15)
        self.digit_images = [self.get_texture(f'resources/textures/digits/{i}.png',
                              [self.digit_size] * 2) for i in range(11)]
        self.digits = dict(zip(map(str, range(11)), self.digit_images))

        self.hud_font   = pg.font.SysFont("arial", max(22, HEIGHT // 36), bold=True)
        self.small_font = pg.font.SysFont("arial", max(18, HEIGHT // 45), bold=True)

    # ── main draw ──────────────────────────────────────────────────────────────

    def draw(self):
        self.draw_background()
        self.render_game_objects()
        self.draw_player_health()
        self.draw_armor()
        self.draw_ammo()
        self.draw_boss_bar()
        self.draw_level_name()

    # ── overlays ───────────────────────────────────────────────────────────────

    def win(self):
        self.screen.blit(self.win_image, (0, 0))

    def game_over(self):
        self.screen.blit(self.game_over_image, (0, 0))

    def player_damage(self):
        self.screen.blit(self.blood_screen, (0, 0))

    # ── HUD ────────────────────────────────────────────────────────────────────

    def draw_player_health(self):
        health = str(self.game.player.health)
        for i, char in enumerate(health):
            self.screen.blit(self.digits[char], (i * self.digit_size, 0))
        self.screen.blit(self.digits['10'], ((i + 1) * self.digit_size, 0))

    def draw_armor(self):
        player = self.game.player
        bar_w  = 180
        bar_h  = 16
        x      = 20
        y      = self.digit_size + 6

        # background
        pg.draw.rect(self.screen, (40, 40, 80), (x, y, bar_w, bar_h), border_radius=4)
        # fill
        ratio = max(0, player.armor) / player.max_armor
        pg.draw.rect(self.screen, (80, 130, 220),
                     (x, y, int(bar_w * ratio), bar_h), border_radius=4)
        pg.draw.rect(self.screen, (160, 160, 255), (x, y, bar_w, bar_h), 1, border_radius=4)

        label = self.small_font.render(f'Armor  {player.armor}/{player.max_armor}',
                                       True, (180, 200, 255))
        self.screen.blit(label, (x + bar_w + 8, y))

    def draw_ammo(self):
        weapon = self.game.weapon
        color  = YELLOW if weapon.ammo > 0 else (200, 50, 50)
        label  = "RELOADING..." if weapon.is_reloading_ammo \
                 else f"Ammo: {weapon.ammo}/{weapon.max_ammo}"
        surf   = self.hud_font.render(label, True, color)
        y_off  = self.digit_size + 28
        self.screen.blit(surf, (20, y_off))

        if not weapon.is_reloading_ammo and weapon.ammo < weapon.max_ammo:
            hint = self.small_font.render("[R] Reload", True, (180, 180, 180))
            self.screen.blit(hint, (20, y_off + surf.get_height() + 2))

    def draw_level_name(self):
        name = LEVELS[self.game.level_index]["name"]
        surf = self.small_font.render(name, True, (200, 200, 200))
        self.screen.blit(surf, (WIDTH - surf.get_width() - 16, 10))

        alive = sum(1 for n in self.game.object_handler.npc_list if n.alive)
        e_surf = self.small_font.render(f"Enemies: {alive}", True, (200, 200, 200))
        self.screen.blit(e_surf, (WIDTH - e_surf.get_width() - 16,
                                   10 + surf.get_height() + 4))

    def draw_boss_bar(self):
        boss = self._active_boss()
        if not boss:
            return
        bar_w = WIDTH // 3
        bar_h = max(22, HEIGHT // 38)
        x = HALF_WIDTH - bar_w // 2
        y = 12
        pg.draw.rect(self.screen, (40, 40, 40),  (x, y, bar_w, bar_h), border_radius=5)
        ratio = max(0, boss.health) / boss.max_health
        pg.draw.rect(self.screen, (210, 30, 30), (x, y, int(bar_w * ratio), bar_h), border_radius=5)
        pg.draw.rect(self.screen, WHITE,         (x, y, bar_w, bar_h), 2, border_radius=5)
        label = self.small_font.render(
            f'{boss.display_name}  {boss.health}/{boss.max_health}', True, WHITE)
        self.screen.blit(label, (HALF_WIDTH - label.get_width() // 2, y + bar_h + 4))

    def _active_boss(self):
        for npc in self.game.object_handler.npc_list:
            if getattr(npc, 'is_boss', False) and npc.alive:
                return npc
        return None

    # ── background / world ─────────────────────────────────────────────────────

    def draw_background(self):
        self.sky_offset = (self.sky_offset + 4.5 * self.game.player.rel) % WIDTH
        self.screen.blit(self.sky_image, (-self.sky_offset, 0))
        self.screen.blit(self.sky_image, (-self.sky_offset + WIDTH, 0))
        pg.draw.rect(self.screen, FLOOR_COLOR, (0, HALF_HEIGHT, WIDTH, HEIGHT))

    def render_game_objects(self):
        objects = sorted(self.game.raycasting.objects_to_render,
                         key=lambda t: t[0], reverse=True)
        for depth, image, pos in objects:
            self.screen.blit(image, pos)

    @staticmethod
    def get_texture(path, res=(TEXTURE_SIZE, TEXTURE_SIZE)):
        texture = pg.image.load(path).convert_alpha()
        return pg.transform.scale(texture, res)

    def load_wall_textures(self):
        return {i: self.get_texture(f'resources/textures/{i}.png') for i in range(1, 6)}