"""Scrolling sky, clouds, hills, and ground.

Parallax means far things move slower than near things. We keep one
camera position (how far the jet has flown) and multiply it by a small
number for the mountains, a bigger number for the clouds, and use it
as-is for the ground. That is the whole trick.
"""

from __future__ import annotations

import math
import random

import pygame

from game.assets import Assets
from game.settings import COLORS, GROUND_Y, INTERNAL_H, INTERNAL_W


class Background:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.sky = _make_sky()
        self.mountains = _make_ridge(
            COLORS["steel"],
            ((22, 1, 0.4), (9, 3, 1.1), (5, 5, 2.2)),
        )
        self.hills = _make_ridge(
            COLORS["green_dark"],
            ((14, 2, 0.8), (6, 4, 0.3)),
        )
        self.ground = _make_ground_tile()
        self.clouds = _make_clouds()

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        surface.blit(self.sky, (0, 0))
        _draw_sun(surface)
        _blit_wrapping(surface, self.mountains, camera * 0.18, GROUND_Y - self.mountains.get_height() - 8)
        _blit_wrapping(surface, self.hills, camera * 0.45, GROUND_Y - self.hills.get_height())
        self._draw_clouds(surface, camera)
        _blit_wrapping(surface, self.ground, camera, GROUND_Y)

    def _draw_clouds(self, surface: pygame.Surface, camera: float) -> None:
        for cloud in self.clouds:
            image = self.assets.get(cloud["name"])
            span = INTERNAL_W + image.get_width() + 30
            # The modulo wraps the cloud back to the right once it leaves
            # the left edge, so we only need a handful of clouds forever.
            x = (cloud["x"] - camera * cloud["factor"]) % span - image.get_width()
            surface.blit(image, (int(x), cloud["y"]))


def _make_clouds() -> list[dict[str, float | str | int]]:
    rng = random.Random(3)
    clouds: list[dict[str, float | str | int]] = []
    # Higher, smaller clouds drift slowly. Lower ones are closer and faster.
    for index in range(8):
        far = index < 4
        clouds.append(
            {
                "x": rng.randint(0, 380),
                "y": rng.randint(16, 36) if far else rng.randint(48, 78),
                "name": "cloud_1" if far else rng.choice(("cloud_0", "cloud_2")),
                "factor": 0.22 if far else 0.58,
            }
        )
    return clouds


def _blit_wrapping(surface: pygame.Surface, tile: pygame.Surface, camera: float, y: int) -> None:
    width = tile.get_width()
    offset = int(camera) % width
    x = -offset
    while x < INTERNAL_W:
        surface.blit(tile, (x, y))
        x += width


def _make_sky() -> pygame.Surface:
    """Dither the sky so it only uses palette colors.

    A smooth blend would invent hundreds of new colors. Instead each pixel
    is one of two neighbors. From a step back it still reads as a gradient.
    """
    surface = pygame.Surface((INTERNAL_W, INTERNAL_H))
    stops = (
        (0.00, COLORS["sky_top"]),
        (0.42, COLORS["sky_deep"]),
        (0.72, COLORS["sky"]),
        (1.00, COLORS["horizon"]),
    )
    # Bayer 2x2 pattern. A pixel takes the darker color when its threshold
    # is above the blend amount, and the lighter color otherwise.
    bayer = ((0, 2), (3, 1))
    horizon = GROUND_Y
    pixels = pygame.PixelArray(surface)
    try:
        for y in range(INTERNAL_H):
            t = min(1.0, y / max(1, horizon - 1))
            left, right, local = _segment(stops, t)
            for x in range(INTERNAL_W):
                threshold = bayer[y & 1][x & 1] / 4
                pixels[x, y] = right if local >= threshold else left
    finally:
        pixels.close()
    return surface


def _segment(
    stops: tuple[tuple[float, tuple[int, int, int]], ...],
    t: float,
) -> tuple[tuple[int, int, int], tuple[int, int, int], float]:
    for index in range(len(stops) - 1):
        start_t, start_color = stops[index]
        end_t, end_color = stops[index + 1]
        if t <= end_t or index == len(stops) - 2:
            span = end_t - start_t or 1
            return start_color, end_color, (t - start_t) / span
    return stops[-1][1], stops[-1][1], 0.0


def _make_ridge(
    color: tuple[int, int, int],
    waves: tuple[tuple[float, int, float], ...],
) -> pygame.Surface:
    """A seamless hill strip. Integer wave counts line the ends up."""
    width = 480
    height = 52
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    for x in range(width):
        rise = 0.0
        for amplitude, cycles, phase in waves:
            rise += amplitude * math.sin((x / width) * cycles * math.tau + phase)
        top = int(height - 8 - rise)
        if top < height:
            pygame.draw.line(surface, color, (x, max(0, top)), (x, height))
    return surface


def _make_ground_tile() -> pygame.Surface:
    width = 32
    height = INTERNAL_H - GROUND_Y
    tile = pygame.Surface((width, height))
    grass = COLORS["green"]
    shade = COLORS["green_dark"]
    dirt = COLORS["sand"]
    soil = COLORS["dark"]
    edge = COLORS["outline"]
    for y in range(height):
        for x in range(width):
            if y == 0:
                color = edge
            elif y < 3:
                color = grass
            elif y < 9:
                color = grass if (x + y * 2) % 5 else shade
            else:
                color = shade if (x * 3 + y) % 4 else soil
            # A stable speck pattern, so the tile doesn't change every launch.
            if y > 3 and (x * 13 + y * 7) % 19 == 0:
                color = dirt
            tile.set_at((x, y), color)
    return tile


def _draw_sun(surface: pygame.Surface) -> None:
    center = (262, 28)
    pygame.draw.circle(surface, COLORS["orange"], center, 8)
    pygame.draw.circle(surface, COLORS["yellow"], center, 6)
    pygame.draw.circle(surface, COLORS["white"], (center[0] - 2, center[1] - 2), 2)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        start = (center[0] + dx * 11, center[1] + dy * 11)
        end = (center[0] + dx * 15, center[1] + dy * 15)
        pygame.draw.line(surface, COLORS["yellow"], start, end)
