"""Drones in the air and targets on the ground.

Both kinds share the same ideas: a world position, hit points, and a
cooldown before they shoot. Drones also fly left. Ground targets stay
put and let the camera bring them toward you.

Adding a ground target
----------------------
1. Draw it in sprite_art.py (or drop a PNG in assets/sprites/).
2. Add a row to GROUND_KINDS below.
3. The spawner already picks a random row from that table.
"""

from __future__ import annotations

import math
import random

import pygame

from game.assets import Assets
from game.effects import blit_glow
from game.settings import (
    COLORS,
    ENEMY_BULLET_DAMAGE,
    INTERNAL_W,
    JET_BULLET_SPEED,
    JET_COOLDOWN,
    JET_HP,
    JET_POINTS,
    JET_SPREAD,
    MIN_GAP,
    START_GAP,
)
from game.sprite_art import ANCHORS
from game.weapons import Bullet

GROUND_KINDS: dict[str, dict[str, float | int | str]] = {
    "tank": {
        "hp": 6,
        "points": 200,
        "cooldown": 140,
        "bullet_speed": 1.40,
        "spread": 0.22,
        "sprite": "tank",
    },
    "radar": {
        "hp": 4,
        "points": 150,
        "cooldown": 100,
        "bullet_speed": 1.75,
        "spread": 0.10,
        "sprite": "radar",
    },
}


class EnemyJet:
    kind = "air"

    def __init__(self, world_x: float, y: float, vx: float, image: pygame.Surface, rng: random.Random) -> None:
        self.world_x = world_x
        self.y = y
        self.vx = vx
        self.w = image.get_width()
        self.h = image.get_height()
        self.hp = JET_HP
        self.points = JET_POINTS
        self.cooldown = rng.uniform(40, 100)
        self.shot_period = JET_COOLDOWN
        self.bullet_speed = JET_BULLET_SPEED
        self.spread = JET_SPREAD
        self.sprite = "enemy_jet"
        self.anim = rng.random() * 10
        self.flash = 0.0
        self.alive = True
        self.rewarded = False

    def screen_x(self, camera: float) -> float:
        return self.world_x - camera

    def screen_rect(self, camera: float) -> pygame.Rect:
        pad = max(3, self.w // 10)
        return pygame.Rect(
            int(self.screen_x(camera)) + pad,
            int(self.y) + pad,
            max(1, self.w - pad * 2),
            max(1, self.h - pad * 2),
        )

    def hurt(self, amount: int) -> bool:
        self.hp -= amount
        self.flash = 8
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(
        self,
        dt: float,
        camera: float,
        player_x: float,
        player_y: float,
        can_shoot: bool,
        rng: random.Random,
        bullet_image: pygame.Surface,
    ) -> Bullet | None:
        self.world_x += self.vx * dt
        self.anim += dt
        self.flash = max(0.0, self.flash - dt)
        self.cooldown -= dt
        if not can_shoot or self.cooldown > 0:
            return None
        sx = self.screen_x(camera)
        if sx < 8 or sx > INTERNAL_W - 8:
            return None
        # Drones only fire when you are somewhere in front of them.
        if player_x > sx + self.w:
            return None
        self.cooldown = self.shot_period
        return self._shoot(sx + 2, self.y + self.h * 0.55, player_x, player_y, rng, bullet_image)

    def _shoot(
        self,
        sx: float,
        sy: float,
        player_x: float,
        player_y: float,
        rng: random.Random,
        bullet_image: pygame.Surface,
    ) -> Bullet:
        dx = player_x - sx
        dy = player_y - sy
        dist = math.hypot(dx, dy) or 1
        vx = dx / dist * self.bullet_speed + rng.uniform(-self.spread, self.spread)
        vy = dy / dist * self.bullet_speed + rng.uniform(-self.spread, self.spread)
        return Bullet(
            sx - bullet_image.get_width() / 2,
            sy - bullet_image.get_height() / 2,
            vx,
            vy,
            "bullet_enemy",
            ENEMY_BULLET_DAMAGE,
            bullet_image,
            die_on_ground=True,
        )

    def draw(self, surface: pygame.Surface, camera: float, assets: Assets) -> None:
        if not self.alive:
            return
        screen_x = int(self.screen_x(camera))
        tick = int(self.anim / 4) % 2
        flame = assets.flipped("flame_0" if tick == 0 else "flame_1")
        ex, ey = ANCHORS["enemy_jet"]["engine"]
        flame_x = screen_x + ex
        flame_y = int(self.y + ey - flame.get_height() / 2)
        blit_glow(surface, (flame_x + 4, flame_y + flame.get_height() // 2), 7, COLORS["red"])
        surface.blit(flame, (flame_x, flame_y))
        body = assets.flash_of(self.sprite) if self.flash > 0 else assets.get(self.sprite)
        surface.blit(body, (screen_x, int(self.y)))


class GroundTarget:
    kind = "ground"

    def __init__(self, world_x: float, y: float, name: str, image: pygame.Surface, rng: random.Random) -> None:
        stats = GROUND_KINDS[name]
        self.name = name
        self.world_x = world_x
        self.y = y
        self.vx = 0.0
        self.w = image.get_width()
        self.h = image.get_height()
        self.hp = int(stats["hp"])
        self.points = int(stats["points"])
        self.shot_period = float(stats["cooldown"])
        self.bullet_speed = float(stats["bullet_speed"])
        self.spread = float(stats["spread"])
        self.sprite = str(stats["sprite"])
        self.cooldown = rng.uniform(50, 120)
        self.flash = 0.0
        self.alive = True
        self.rewarded = False

    def screen_x(self, camera: float) -> float:
        return self.world_x - camera

    def screen_rect(self, camera: float) -> pygame.Rect:
        return pygame.Rect(int(self.screen_x(camera)) + 1, int(self.y) + 1, self.w - 2, self.h - 2)

    def hurt(self, amount: int) -> bool:
        self.hp -= amount
        self.flash = 8
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(
        self,
        dt: float,
        camera: float,
        player_x: float,
        player_y: float,
        can_shoot: bool,
        rng: random.Random,
        bullet_image: pygame.Surface,
    ) -> Bullet | None:
        self.flash = max(0.0, self.flash - dt)
        self.cooldown -= dt
        if not can_shoot or self.cooldown > 0:
            return None
        sx = self.screen_x(camera)
        if sx < 0 or sx > INTERNAL_W - self.w:
            return None
        self.cooldown = self.shot_period
        muzzle_x = sx + self.w / 2
        muzzle_y = self.y + 2
        return self._shoot(muzzle_x, muzzle_y, player_x, player_y, rng, bullet_image)

    def _shoot(
        self,
        sx: float,
        sy: float,
        player_x: float,
        player_y: float,
        rng: random.Random,
        bullet_image: pygame.Surface,
    ) -> Bullet:
        dx = player_x - sx
        dy = player_y - sy
        dist = math.hypot(dx, dy) or 1
        vx = dx / dist * self.bullet_speed + rng.uniform(-self.spread, self.spread)
        vy = dy / dist * self.bullet_speed + rng.uniform(-self.spread, self.spread)
        return Bullet(
            sx - bullet_image.get_width() / 2,
            sy - bullet_image.get_height() / 2,
            vx,
            vy,
            "bullet_enemy",
            ENEMY_BULLET_DAMAGE,
            bullet_image,
            die_on_ground=True,
        )

    def draw(self, surface: pygame.Surface, camera: float, assets: Assets) -> None:
        if not self.alive:
            return
        body = assets.flash_of(self.sprite) if self.flash > 0 else assets.get(self.sprite)
        surface.blit(body, (int(self.screen_x(camera)), int(self.y)))


class Spawner:
    """Decides when the next drone or ground target shows up."""

    def __init__(self) -> None:
        self.next_at = 560.0

    def opening(self, world) -> None:
        # A few targets are already ahead so the first seconds aren't empty.
        # `world` is a World. It isn't annotated here because that class
        # imports this file, and two files can't import each other cleanly.
        world.spawn_jet(world_x=375, y=66)
        world.spawn_jet(world_x=488, y=124)
        world.spawn_ground(world_x=435, kind="tank")
        world.spawn_ground(world_x=585, kind="radar")
        # The next wave starts soon, so the sky doesn't go empty after this group.
        self.next_at = 450.0

    def update(self, world) -> None:
        camera = world.camera
        if camera < self.next_at:
            return
        jets = sum(1 for enemy in world.enemies if isinstance(enemy, EnemyJet))
        grounds = sum(1 for enemy in world.enemies if isinstance(enemy, GroundTarget))
        roll = world.rng.random()
        if jets < 4 and (roll < 0.62 or grounds >= 3):
            world.spawn_jet()
            if jets < 3 and world.rng.random() < 0.34:
                world.spawn_jet()
        elif grounds < 3:
            world.spawn_ground()
        elif jets < 5:
            world.spawn_jet()
        gap = max(MIN_GAP, START_GAP - camera / 45)
        self.next_at = camera + gap
