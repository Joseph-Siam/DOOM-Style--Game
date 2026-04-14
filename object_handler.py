from sprite_object import *
from npc import *
from random import randrange
from map import LEVELS
import math


# ── Pickup base ────────────────────────────────────────────────────────────────

class Pickup(SpriteObject):
    """A collectible item the player walks over."""
    PICKUP_RADIUS = 0.65

    def __init__(self, game, path, pos=(3.5, 3.5), scale=0.4, shift=0.1):
        super().__init__(game, path=path, pos=pos, scale=scale, shift=shift)
        self.active = True

    def is_player_near(self):
        dx = self.game.player.x - self.x
        dy = self.game.player.y - self.y
        return math.hypot(dx, dy) < self.PICKUP_RADIUS

    def update(self):
        if self.active:
            super().update()

    def apply(self):
        """Override in subclasses."""
        pass


class HealthPickup(Pickup):
    """
    Heals the player by heal_amount.
    Asset: resources/sprites/static_sprites/candlebra.png  (placeholder)
    Ideal: resources/sprites/pickups/medkit.png
    """
    def __init__(self, game, pos=(3.5, 3.5)):
        super().__init__(
            game,
            path='resources/sprites/static_sprites/candlebra.png',
            pos=pos, scale=0.45, shift=0.05
        )
        self.heal_amount = 30

    def apply(self):
        if self.game.player.health < 100:
            self.game.player.heal(self.heal_amount)
            self.active = False


class AmmoPickup(Pickup):
    """
    Gives the player extra ammo.
    Asset: resources/sprites/static_sprites/candlebra.png  (placeholder)
    Ideal: resources/sprites/pickups/ammo.png
    """
    def __init__(self, game, pos=(3.5, 3.5)):
        super().__init__(
            game,
            path='resources/sprites/static_sprites/candlebra.png',
            pos=pos, scale=0.38, shift=0.12
        )
        self.ammo_amount = 8

    def apply(self):
        if self.game.weapon.ammo < self.game.weapon.max_ammo:
            self.game.weapon.add_ammo(self.ammo_amount)
            self.active = False


# ── ObjectHandler ──────────────────────────────────────────────────────────────

class ObjectHandler:
    # Maps the string key used in LEVELS["enemies"] to NPC classes.
    NPC_MAP = {
        "soldier":        SoldierNPC,
        "caco":           CacoDemonNPC,
        "cyber":          CyberDemonNPC,
        "lost_soul":      LostSoulNPC,
        "pain_elemental": PainElementalNPC,
    }

    def __init__(self, game):
        self.game = game
        self.sprite_list  = []
        self.npc_list     = []
        self.pickup_list  = []
        self.npc_positions = {}

        self.static_sprite_path = 'resources/sprites/static_sprites/'
        self.anim_sprite_path   = 'resources/sprites/animated_sprites/'
        self.restricted_area    = {(i, j) for i in range(4) for j in range(8)}

        self._load_decor()
        self._spawn_npcs()
        self._spawn_pickups()

    # ── decoration sprites ─────────────────────────────────────────────────────

    def _load_decor(self):
        add = self.add_sprite
        ap  = self.anim_sprite_path
        add(AnimatedSprite(self.game))
        add(AnimatedSprite(self.game, pos=(1.5, 1.5)))
        add(AnimatedSprite(self.game, pos=(1.5, 7.5)))
        add(AnimatedSprite(self.game, pos=(5.5, 3.25)))
        add(AnimatedSprite(self.game, pos=(5.5, 4.75)))
        add(AnimatedSprite(self.game, pos=(7.5, 2.5)))
        add(AnimatedSprite(self.game, pos=(7.5, 5.5)))
        add(AnimatedSprite(self.game, pos=(14.5, 1.5)))
        add(AnimatedSprite(self.game, pos=(14.5, 4.5)))
        for pos in [(14.5,5.5),(14.5,7.5),(12.5,7.5),(9.5,7.5),
                    (14.5,12.5),(9.5,20.5),(10.5,20.5),(3.5,14.5),(3.5,18.5)]:
            add(AnimatedSprite(self.game, path=ap + 'red_light/0.png', pos=pos))
        add(AnimatedSprite(self.game, pos=(14.5, 24.5)))
        add(AnimatedSprite(self.game, pos=(14.5, 30.5)))
        add(AnimatedSprite(self.game, pos=(1.5,  30.5)))
        add(AnimatedSprite(self.game, pos=(1.5,  24.5)))

    # ── NPC spawning ───────────────────────────────────────────────────────────

    def _spawn_npcs(self):
        level_data = LEVELS[self.game.level_index]
        for key, count in level_data["enemies"].items():
            cls = self.NPC_MAP.get(key)
            if cls:
                for _ in range(count):
                    x, y = self._free_pos()
                    self.add_npc(cls(self.game, pos=(x + 0.5, y + 0.5)))

    # ── pickup spawning ────────────────────────────────────────────────────────

    def _spawn_pickups(self):
        level_data = LEVELS[self.game.level_index]
        for _ in range(level_data.get("health_pickups", 3)):
            x, y = self._free_pos()
            self.pickup_list.append(HealthPickup(self.game, pos=(x + 0.5, y + 0.5)))
        for _ in range(level_data.get("ammo_pickups", 3)):
            x, y = self._free_pos()
            self.pickup_list.append(AmmoPickup(self.game, pos=(x + 0.5, y + 0.5)))

    # ── helpers ────────────────────────────────────────────────────────────────

    def _free_pos(self):
        used = {npc.map_pos for npc in self.npc_list}
        used |= {(int(p.x), int(p.y)) for p in self.pickup_list}
        pos = x, y = randrange(self.game.map.cols), randrange(self.game.map.rows)
        while pos in self.game.map.world_map or pos in self.restricted_area or pos in used:
            pos = x, y = randrange(self.game.map.cols), randrange(self.game.map.rows)
        return x, y

    # ── win condition ──────────────────────────────────────────────────────────

    def check_win(self):
        if not self.npc_positions:
            if self.game.level_index < len(LEVELS) - 1:
                self.game.level_index += 1
                self.game.new_game()
            else:
                self.game.object_renderer.win()
                pg.display.flip()
                pg.time.delay(2000)
                self.game.new_game()

    # ── update ─────────────────────────────────────────────────────────────────

    def _update_pickups(self):
        for p in self.pickup_list:
            p.update()
            if p.active and p.is_player_near():
                p.apply()
        self.pickup_list = [p for p in self.pickup_list if p.active]

    def update(self):
        self.npc_positions = {npc.map_pos for npc in self.npc_list if npc.alive}
        [s.update() for s in self.sprite_list]
        [n.update() for n in self.npc_list]
        self._update_pickups()
        self.check_win()

    def add_npc(self, npc):
        self.npc_list.append(npc)

    def add_sprite(self, sprite):
        self.sprite_list.append(sprite)
