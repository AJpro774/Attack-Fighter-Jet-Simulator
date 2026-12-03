"""Title, pause, and game-over panels.

These functions only draw. The key presses that leave each screen live
in game.py, next to the rest of the controls.
"""

from __future__ import annotations

import math

import pygame

from game.assets import Assets
from game.pixelfont import draw_text
from game.settings import (
    COLORS,
    GAME_VERSION,
    GROUND_Y,
    INTERNAL_H,
    INTERNAL_W,
    PLAYER_ENGINE,
)

_DIM: pygame.Surface | None = None


def draw_title(surface: pygame.Surface, assets: Assets, time: float, best: int) -> None:
    white = COLORS["white"]
    draw_text(surface, "ROGUE DRONES AHEAD", INTERNAL_W // 2, 18, COLORS["yellow"], align="center")
    draw_text(surface, "ATTACK", INTERNAL_W // 2, 32, white, scale=3, align="center")
    draw_text(surface, "WING", INTERNAL_W // 2, 58, COLORS["orange"], scale=3, align="center")

    bob = math.sin(time * 0.07) * 3
    _draw_decor_jet(surface, assets, 22, 86 + bob, time)

    if int(time / 28) % 2 == 0:
        draw_text(surface, "PRESS ENTER", INTERNAL_W // 2, 112, white, align="center")
    draw_text(surface, "ARROWS OR WASD FLY", INTERNAL_W // 2, 128, COLORS["highlight"], align="center")
    draw_text(surface, "SPACE GUN   X MISSILE", INTERNAL_W // 2, 138, COLORS["highlight"], align="center")
    draw_text(
        surface,
        f"BEST {best:06d}",
        8,
        INTERNAL_H - 12,
        COLORS["sand"],
    )
    draw_text(surface, f"V{GAME_VERSION}", INTERNAL_W - 6, INTERNAL_H - 12, COLORS["sand"], align="right")


def draw_hint(surface: pygame.Surface) -> None:
    # Low on the screen, above the tanks, and only for the first few seconds.
    draw_text(
        surface,
        "SPACE SHOOTS    X MISSILE",
        INTERNAL_W // 2,
        GROUND_Y - 20,
        COLORS["white"],
        align="center",
    )


def draw_pause(surface: pygame.Surface) -> None:
    _dim(surface)
    _panel(surface, pygame.Rect(78, 48, 164, 78))
    draw_text(surface, "PAUSED", INTERNAL_W // 2, 58, COLORS["white"], scale=2, align="center")
    draw_text(surface, "ENTER RESUME", INTERNAL_W // 2, 82, COLORS["highlight"], align="center")
    draw_text(surface, "R RETRY   ESC TITLE", INTERNAL_W // 2, 96, COLORS["highlight"], align="center")


def draw_game_over(surface: pygame.Surface, score: int, best: int, new_best: bool) -> None:
    _dim(surface)
    _panel(surface, pygame.Rect(58, 40, 204, 100))
    draw_text(surface, "GAME OVER", INTERNAL_W // 2, 50, COLORS["white"], scale=2, align="center")
    draw_text(surface, f"SCORE {score:06d}", INTERNAL_W // 2, 74, COLORS["yellow"], align="center")
    if new_best:
        draw_text(surface, "NEW BEST!", INTERNAL_W // 2, 88, COLORS["orange"], align="center")
    else:
        draw_text(surface, f"BEST {best:06d}", INTERNAL_W // 2, 88, COLORS["highlight"], align="center")
    draw_text(surface, "ENTER RETRY", INTERNAL_W // 2, 106, COLORS["white"], align="center")
    draw_text(surface, "ESC TITLE", INTERNAL_W // 2, 118, COLORS["highlight"], align="center")


def _draw_decor_jet(surface: pygame.Surface, assets: Assets, x: float, y: float, time: float) -> None:
    flame_name = "flame_2" if int(time / 4) % 2 == 0 else "flame_1"
    flame = assets.get(flame_name)
    body = assets.get("player")
    flame_x = int(x + PLAYER_ENGINE[0] - flame.get_width())
    flame_y = int(y + PLAYER_ENGINE[1] - flame.get_height() / 2)
    surface.blit(flame, (flame_x, flame_y))
    surface.blit(body, (int(x), int(y)))


def _dim(surface: pygame.Surface) -> None:
    global _DIM
    if _DIM is None:
        _DIM = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
        _DIM.fill((*COLORS["outline"], 150))
    surface.blit(_DIM, (0, 0))


def _panel(surface: pygame.Surface, rect: pygame.Rect) -> None:
    surface.fill(COLORS["dark"], rect)
    pygame.draw.rect(surface, COLORS["highlight"], rect, 1)
    pygame.draw.rect(surface, COLORS["outline"], rect.inflate(-2, -2), 1)
