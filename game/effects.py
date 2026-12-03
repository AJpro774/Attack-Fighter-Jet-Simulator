"""Explosions, sparks, engine smoke, floating scores, and pickups.

These are screen candy plus the two pickups. None of them shoot.
Positions that should stay glued to the world (a wreck, a crate, smoke)
store a world_x. Drawing subtracts the camera, same as the enemies.
"""

from __future__ import annotations

import math

import pygame

from game.assets import Assets
from game.pixelfont import draw_text
from game.settings import COLORS, INTERNAL_H, INTERNAL_W


class Explosion:
    FRAME_COUNT = 5

    def __init__(
        self,
        world_x: float,
        y: float,
        assets: Assets,
        scale: int = 1,
        frame_time: float = 6,
    ) -> None:
        self.world_x = world_x
        self.y = y
        self.frame_time = frame_time
        self.t = 0.0
        self.images: list[pygame.Surface] = []
        for index in range(self.FRAME_COUNT):
            image = assets.get(f"explosion_{index}")
            if scale != 1:
                image = pygame.transform.scale(
                    image,
                    (image.get_width() * scale, image.get_height() * scale),
                )
            self.images.append(image)

    @property
    def alive(self) -> bool:
        return self.t < self.frame_time * len(self.images)

    def update(self, dt: float) -> None:
        self.t += dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        if not self.alive:
            return
        index = min(len(self.images) - 1, int(self.t / self.frame_time))
        image = self.images[index]
        x = int(self.world_x - camera - image.get_width() / 2)
        y = int(self.y - image.get_height() / 2)
        surface.blit(image, (x, y))


class Spark:
    def __init__(self, world_x: float, y: float, vx: float, vy: float, color: tuple[int, int, int], life: float) -> None:
        self.world_x = world_x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life

    def update(self, dt: float) -> None:
        self.world_x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 0.05 * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        x = int(self.world_x - camera)
        y = int(self.y)
        if 0 <= x < INTERNAL_W and 0 <= y < INTERNAL_H:
            surface.set_at((x, y), self.color)


class Puff:
    """One pixel of engine smoke. Faster flight leaves the puffs farther apart."""

    def __init__(self, world_x: float, y: float) -> None:
        self.world_x = world_x
        self.y = y
        self.life = 16.0

    def update(self, dt: float) -> None:
        self.life -= dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        x = int(self.world_x - camera)
        y = int(self.y)
        if not (0 <= x < INTERNAL_W and 0 <= y < INTERNAL_H):
            return
        color = COLORS["highlight"] if self.life > 8 else COLORS["cloud"]
        surface.set_at((x, y), color)


class FloatText:
    def __init__(self, world_x: float, y: float, text: str, color: tuple[int, int, int]) -> None:
        self.world_x = world_x
        self.y = y
        self.text = text
        self.color = color
        self.life = 45.0

    def update(self, dt: float) -> None:
        self.y -= 0.35 * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        if self.life < 12 and int(self.life / 3) % 2 == 0:
            return
        draw_text(surface, self.text, int(self.world_x - camera), int(self.y), self.color)


class Pickup:
    def __init__(self, world_x: float, y: float, kind: str, image: pygame.Surface) -> None:
        self.world_x = world_x
        self.y0 = y
        self.y = y
        self.kind = kind
        self.w = image.get_width()
        self.h = image.get_height()
        self.life = 420.0
        self.phase = world_x * 0.07

    @property
    def alive(self) -> bool:
        return self.life > 0

    def update(self, dt: float, age: float) -> None:
        self.life -= dt
        # A little bob so a crate doesn't look glued to the air.
        self.y = self.y0 + math.sin(age * 0.12 + self.phase) * 2

    def rect(self, camera: float) -> pygame.Rect:
        return pygame.Rect(int(self.world_x - camera), int(self.y), self.w, self.h)

    def draw(self, surface: pygame.Surface, camera: float, assets: Assets) -> None:
        if self.life < 90 and int(self.life / 4) % 2 == 0:
            return
        name = "pickup_health" if self.kind == "health" else "pickup_missile"
        surface.blit(assets.get(name), (int(self.world_x - camera), int(self.y)))
