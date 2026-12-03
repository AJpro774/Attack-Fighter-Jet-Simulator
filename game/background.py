"""Scrolling sky, clouds, hills, and ground.

Parallax means far things move slower than near things. One camera
position (how far the jet has flown) is multiplied by a small number
for the far mountains, a larger number for the near hills, and used
as-is for the ground.

The sky is a smooth color blend, not a dither pattern. Distant ridges
are paler and bluer than the near hills. That fade is atmospheric
perspective: air between you and a mountain washes the color out.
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
        self.sun_glow = _soft_disc(46, COLORS["sun"], 90)
        self.haze = _make_haze()
        self.far = _make_ridge(
            (132, 156, 184),
            (196, 214, 228),
            (96, 118, 146),
            78,
            ((26, 1, 0.4), (10, 3, 1.2), (5, 5, 0.6)),
        )
        self.mid = _make_ridge(
            (78, 112, 128),
            (150, 178, 176),
            (48, 78, 92),
            64,
            ((18, 2, 0.9), (8, 4, 0.2)),
        )
        self.hills = _make_ridge(
            (48, 104, 68),
            (132, 176, 110),
            (24, 62, 42),
            58,
            ((16, 2, 1.4), (7, 5, 0.5)),
        )
        self.ground = _make_ground_tile()
        self.clouds = _make_clouds()

    def draw(self, surface: pygame.Surface, camera: float) -> None:
        surface.blit(self.sky, (0, 0))
        surface.blit(self.sun_glow, (INTERNAL_W - 150, 8))
        _draw_sun(surface)
        _blit_wrapping(surface, self.far, camera * 0.08, GROUND_Y - self.far.get_height() - 28)
        self._draw_clouds(surface, camera, far=True)
        _blit_wrapping(surface, self.mid, camera * 0.2, GROUND_Y - self.mid.get_height() - 8)
        surface.blit(self.haze, (0, GROUND_Y - self.haze.get_height()))
        _blit_wrapping(surface, self.hills, camera * 0.42, GROUND_Y - self.hills.get_height() + 6)
        self._draw_clouds(surface, camera, far=False)
        _blit_wrapping(surface, self.ground, camera, GROUND_Y)

    def _draw_clouds(self, surface: pygame.Surface, camera: float, far: bool) -> None:
        for cloud in self.clouds:
            if bool(cloud["far"]) != far:
                continue
            image = self.assets.get(str(cloud["name"]))
            span = INTERNAL_W + image.get_width() + 40
            x = (float(cloud["x"]) - camera * float(cloud["factor"])) % span - image.get_width()
            surface.blit(image, (int(x), int(cloud["y"])))


def _make_clouds() -> list[dict[str, float | str | int | bool]]:
    rng = random.Random(3)
    clouds: list[dict[str, float | str | int | bool]] = []
    for index in range(11):
        far = index < 5
        clouds.append(
            {
                "x": rng.randint(0, 520),
                "y": rng.randint(28, 58) if far else rng.randint(70, 120),
                "name": "cloud_1" if far else rng.choice(("cloud_0", "cloud_2")),
                "factor": 0.15 if far else 0.48,
                "far": far,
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


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _make_sky() -> pygame.Surface:
    """A real vertical blend. Each row is one color, so the scale stays crisp."""
    surface = pygame.Surface((INTERNAL_W, INTERNAL_H))
    stops = (
        (0.00, COLORS["sky_top"]),
        (0.38, COLORS["sky_deep"]),
        (0.68, COLORS["sky"]),
        (0.86, COLORS["horizon"]),
        (1.00, (255, 228, 196)),
    )
    horizon = GROUND_Y
    for y in range(INTERNAL_H):
        t = min(1.0, y / max(1, horizon - 1))
        color = _sample(stops, t)
        pygame.draw.line(surface, color, (0, y), (INTERNAL_W, y))
    return surface


def _sample(stops: tuple[tuple[float, tuple[int, int, int]], ...], t: float) -> tuple[int, int, int]:
    for index in range(len(stops) - 1):
        start_t, start = stops[index]
        end_t, end = stops[index + 1]
        if t <= end_t or index == len(stops) - 2:
            span = end_t - start_t or 1
            return _lerp(start, end, (t - start_t) / span)
    return stops[-1][1]


def _make_haze() -> pygame.Surface:
    """A pale band in front of the far mountains, like humid air at the horizon."""
    height = 42
    haze = pygame.Surface((INTERNAL_W, height), pygame.SRCALPHA)
    for y in range(height):
        alpha = int(100 * (y / height) ** 1.4)
        pygame.draw.line(haze, (255, 214, 176, alpha), (0, y), (INTERNAL_W, y))
    return haze


def _soft_disc(radius: int, color: tuple[int, int, int], peak: int) -> pygame.Surface:
    size = radius * 2
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    disc.fill((0, 0, 0, 0))
    for ring in range(radius, 0, -1):
        fade = (1 - ring / radius) ** 1.8
        alpha = int(peak * fade)
        if alpha < 3:
            continue
        pygame.draw.circle(disc, (*color, alpha), (radius, radius), ring)
    return disc


def _make_ridge(
    base: tuple[int, int, int],
    highlight: tuple[int, int, int],
    shadow: tuple[int, int, int],
    height: int,
    waves: tuple[tuple[float, int, float], ...],
) -> pygame.Surface:
    """A hill strip. The top of each slope is lighter, so the ridge has volume."""
    width = 640
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    for x in range(width):
        rise = 0.0
        for amplitude, cycles, phase in waves:
            rise += amplitude * math.sin((x / width) * cycles * math.tau + phase)
        top = int(height - 12 - rise)
        top = max(0, min(height - 1, top))
        for y in range(top, height):
            t = (y - top) / max(1, height - top)
            if t < 0.22:
                color = _lerp(highlight, base, t / 0.22)
            elif t > 0.72:
                color = _lerp(base, shadow, (t - 0.72) / 0.28)
            else:
                color = base
            surface.set_at((x, y), (*color, 255))
    return surface


def _make_ground_tile() -> pygame.Surface:
    width = 64
    height = INTERNAL_H - GROUND_Y
    tile = pygame.Surface((width, height))
    top = (118, 176, 96)
    mid = (52, 122, 68)
    deep = (28, 64, 42)
    for y in range(height):
        t = y / max(1, height - 1)
        row = _lerp(top, deep, t) if t < 0.45 else _lerp(mid, deep, (t - 0.45) / 0.55)
        for x in range(width):
            # A slow wave, not a dot grid, so the field reads as grass.
            wave = 0.5 + 0.5 * math.sin(x * 0.22 + y * 0.15)
            color = _lerp(row, top if y < 8 else mid, wave * 0.28)
            if y == 0:
                color = (16, 48, 32)
            elif y < 5 and math.sin(x * 0.7) > 0.72:
                color = _lerp(color, (190, 214, 130), 0.55)
            tile.set_at((x, y), color)
    return tile


def _draw_sun(surface: pygame.Surface) -> None:
    center = (INTERNAL_W - 78, 36)
    pygame.draw.circle(surface, COLORS["orange"], center, 11)
    pygame.draw.circle(surface, COLORS["yellow"], center, 8)
    pygame.draw.circle(surface, COLORS["sun"], (center[0] - 2, center[1] - 2), 3)
