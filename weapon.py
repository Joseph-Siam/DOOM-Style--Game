from sprite_object import *
from collections import deque
import pygame as pg


class Weapon(AnimatedSprite):
    def __init__(self, game, path='resources/sprites/weapon/shotgun/0.png',
                 scale=0.4, animation_time=90):
        super().__init__(game=game, path=path, scale=scale, animation_time=animation_time)
        self.images = deque(
            [pg.transform.smoothscale(img,
             (self.image.get_width() * scale, self.image.get_height() * scale))
             for img in self.images]
        )
        self.weapon_pos = (
            HALF_WIDTH - self.images[0].get_width() // 2,
            HEIGHT - self.images[0].get_height()
        )
        self.reloading = False
        self.num_images = len(self.images)
        self.frame_counter = 0
        self.damage = 50

        # ── ammo ──
        self.max_ammo = 30
        self.ammo = 12
        self.is_reloading_ammo = False   # True when the player pressed R

    # ── public helpers ─────────────────────────────────────────────────────────

    def add_ammo(self, amount):
        self.ammo = min(self.max_ammo, self.ammo + amount)

    def start_reload(self):
        """Called by Player when R is pressed."""
        if not self.reloading and self.ammo < self.max_ammo:
            self.reloading = True
            self.is_reloading_ammo = True

    # ── internal ───────────────────────────────────────────────────────────────

    def animate_shot(self):
        if self.reloading:
            self.game.player.shot = False
            if self.animation_trigger:
                self.images.rotate(-1)
                self.image = self.images[0]
                self.frame_counter += 1
                if self.frame_counter == self.num_images:
                    self.reloading = False
                    self.frame_counter = 0
                    if self.is_reloading_ammo:
                        self.ammo = self.max_ammo      # refill when R-reload finishes
                        self.is_reloading_ammo = False

    def draw(self):
        self.game.screen.blit(self.images[0], self.weapon_pos)

    def update(self):
        self.check_animation_time()
        self.animate_shot()
