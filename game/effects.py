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

_GLOWS: dict[tuple[int, tuple[int, int, int]], pygame.Surface] = {}


def blit_glow(surface: pygame.Surface, center: tuple[float, float], radius: int, color: tuple[int, int, int]) -> None:
    """A soft colored disc. Nearest-neighbor scaling keeps the steps chunky on purpose."""
    if radius < 2:
        return
    key = (radius, color)
    glow = _GLOWS.get(key)
    if glow is None:
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        glow.fill((0, 0, 0, 0))
        for ring in range(radius, 0, -1):
            # Alpha falls off so the middle is bright and the rim disappears.
            fade = (1 - ring / radius) ** 1.6
            alpha = int(150 * fade)
            if alpha < 4:
                continue
            pygame.draw.circle(glow, (*color, alpha), (radius, radius), ring)
        _GLOWS[key] = glow
    surface.blit(glow, (int(center[0]) - radius, int(center[1]) - radius))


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
        # A warm halo behind the painted burst, stronger while it is young.
        halo = 8 + index * 3
        blit_glow(surface, (x + image.get_width() / 2, y + image.get_height() / 2), halo, (255, 140, 48))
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
        self.vy += 0.08 * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        x = int(self.world_x - camera)
        y = int(self.y)
        if 0 <= x < INTERNAL_W and 0 <= y < INTERNAL_H:
            surface.set_at((x, y), self.color)


class Puff:
    """A small puff of engine smoke. Faster flight leaves them farther apart."""

    def __init__(self, world_x: float, y: float) -> None:
        self.world_x = world_x
        self.y = y
        self.life = 18.0
        self.max_life = 18.0

    def update(self, dt: float) -> None:
        self.life -= dt
        self.y -= 0.08 * dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        x = int(self.world_x - camera)
        y = int(self.y)
        if not (0 <= x < INTERNAL_W and 0 <= y < INTERNAL_H):
            return
        fade = max(0.0, self.life / self.max_life)
        alpha = int(160 * fade)
        size = 2 if fade > 0.45 else 3
        puff = pygame.Surface((size, size), pygame.SRCALPHA)
        color = COLORS["highlight"] if fade > 0.5 else COLORS["cloud"]
        puff.fill((*color, alpha))
        surface.blit(puff, (x, y))


class Smoke:
    """Trail behind a missile. It grows faint and drifts up."""

    def __init__(self, world_x: float, y: float) -> None:
        self.world_x = world_x
        self.y = y
        self.life = 26.0
        self.max_life = 26.0

    def update(self, dt: float) -> None:
        self.life -= dt
        self.y -= 0.12 * dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        fade = max(0.0, self.life / self.max_life)
        size = 2 + int((1 - fade) * 3)
        x = int(self.world_x - camera - size / 2)
        y = int(self.y - size / 2)
        if x < -8 or x > INTERNAL_W or y < -8 or y > INTERNAL_H:
            return
        puff = pygame.Surface((size, size), pygame.SRCALPHA)
        puff.fill((176, 190, 206, int(130 * fade)))
        surface.blit(puff, (x, y))


class Debris:
    """A tiny chunk that falls after something breaks."""

    def __init__(self, world_x: float, y: float, vx: float, vy: float, color: tuple[int, int, int]) -> None:
        self.world_x = world_x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = 28.0

    def update(self, dt: float) -> None:
        self.world_x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 0.12 * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        x = int(self.world_x - camera)
        y = int(self.y)
        if 0 <= x < INTERNAL_W - 1 and 0 <= y < INTERNAL_H - 1:
            surface.fill(self.color, (x, y, 2, 2))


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
