"""Cannon shots and the one missile type.

Bullets fly in a straight line. Missiles steer gently toward one target
chosen when you fire. If nothing is in front of you, the missile just
goes straight — you still have to aim.
"""

from __future__ import annotations

import pygame

from game.assets import Assets
from game.settings import (
    GROUND_Y,
    INTERNAL_H,
    INTERNAL_W,
    MISSILE_LIFE,
    MISSILE_MAX_VY,
    MISSILE_TURN,
    MISSILE_VX,
)


class Bullet:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        sprite: str,
        damage: int,
        image: pygame.Surface,
        die_on_ground: bool = False,
    ) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.sprite = sprite
        self.damage = damage
        self.w = image.get_width()
        self.h = image.get_height()
        self.die_on_ground = die_on_ground
        self.alive = True

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x < -24 or self.x > INTERNAL_W + 24 or self.y < -24 or self.y > INTERNAL_H + 24:
            self.alive = False
        if self.die_on_ground and self.y > GROUND_Y:
            self.alive = False

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface: pygame.Surface, assets: Assets) -> None:
        if self.alive:
            surface.blit(assets.get(self.sprite), (int(self.x), int(self.y)))


class Missile:
    def __init__(self, x: float, y: float, image: pygame.Surface, target: object | None) -> None:
        self.x = x
        self.y = y
        self.vx = MISSILE_VX
        self.vy = 0.0
        self.w = image.get_width()
        self.h = image.get_height()
        self.target = target
        self.life = MISSILE_LIFE
        self.alive = True
        self.hit_ground = False

    def update(self, dt: float) -> None:
        target = self.target
        if target is not None and target.alive:
            dy = (target.y + target.h / 2) - (self.y + self.h / 2)
            if dy > 3:
                self.vy = min(MISSILE_MAX_VY, self.vy + MISSILE_TURN * dt)
            elif dy < -3:
                self.vy = max(-MISSILE_MAX_VY, self.vy - MISSILE_TURN * dt)
        else:
            self.vy *= 0.94
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        # Stay "alive" for the rest of this frame if we reached the ground,
        # so a missile can still hit a tank it dived into. World removes it
        # after the collision check.
        if self.y + self.h >= GROUND_Y:
            self.hit_ground = True
            self.y = GROUND_Y - self.h
        elif self.life <= 0 or self.x > INTERNAL_W + 20 or self.y < -20:
            self.alive = False

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def draw(self, surface: pygame.Surface, assets: Assets) -> None:
        if not self.alive:
            return
        flame_name = "flame_0" if int(self.life / 3) % 2 == 0 else "flame_1"
        flame = assets.get(flame_name)
        body = assets.get("missile")
        flame_x = int(self.x) - flame.get_width() + 2
        flame_y = int(self.y) + body.get_height() // 2 - flame.get_height() // 2
        surface.blit(flame, (flame_x, flame_y))
        surface.blit(body, (int(self.x), int(self.y)))
