"""Title, pause, and game-over panels.

These functions only draw. The key presses that leave each screen live
in game.py, next to the rest of the controls.
"""

from __future__ import annotations

import math

import pygame

from game.assets import Assets
from game.pixelfont import draw_text
from game.settings import COLORS, GAME_VERSION, GROUND_Y, INTERNAL_H, INTERNAL_W
from game.sprite_art import ANCHORS

_DIM: pygame.Surface | None = None


def draw_title(surface: pygame.Surface, assets: Assets, time: float, best: int) -> None:
    white = COLORS["white"]
    cx = INTERNAL_W // 2
    draw_text(surface, "ROGUE DRONES AHEAD", cx, 28, COLORS["yellow"], align="center", outline=False, shadow=True)
    draw_text(surface, "ATTACK", cx, 46, white, scale=3, align="center")
    draw_text(surface, "WING", cx, 78, COLORS["orange"], scale=3, align="center")

    bob = math.sin(time * 0.07) * 4
    _draw_decor_jet(surface, assets, 36, 128 + bob, time)

    # A small panel so the prompt stays readable over the hills.
    _panel(surface, pygame.Rect(cx - 108, 168, 216, 50))
    if int(time / 28) % 2 == 0:
        draw_text(surface, "PRESS ENTER", cx, 174, white, align="center", outline=False, shadow=True)
    draw_text(surface, "ARROWS OR WASD FLY", cx, 188, COLORS["highlight"], align="center", outline=False, shadow=True)
    draw_text(surface, "SPACE GUN   X MISSILE", cx, 200, COLORS["highlight"], align="center", outline=False, shadow=True)
    draw_text(surface, f"BEST {best:06d}", 10, INTERNAL_H - 14, COLORS["sand"], outline=False, shadow=True)
    draw_text(
        surface,
        f"V{GAME_VERSION}",
        INTERNAL_W - 8,
        INTERNAL_H - 14,
        COLORS["sand"],
        align="right",
        outline=False,
        shadow=True,
    )


def draw_hint(surface: pygame.Surface) -> None:
    # Low on the screen, above the tanks, and only for the first few seconds.
    draw_text(
        surface,
        "SPACE SHOOTS    X MISSILE",
        INTERNAL_W // 2,
        GROUND_Y - 28,
        COLORS["white"],
        align="center",
    )


def draw_pause(surface: pygame.Surface) -> None:
    _dim(surface)
    _panel(surface, pygame.Rect(INTERNAL_W // 2 - 120, 78, 240, 96))
    cx = INTERNAL_W // 2
    draw_text(surface, "PAUSED", cx, 92, COLORS["white"], scale=2, align="center")
    draw_text(surface, "ENTER RESUME", cx, 122, COLORS["highlight"], align="center", outline=False, shadow=True)
    draw_text(surface, "R RETRY   ESC TITLE", cx, 140, COLORS["highlight"], align="center", outline=False, shadow=True)


def draw_game_over(surface: pygame.Surface, score: int, best: int, new_best: bool) -> None:
    _dim(surface)
    _panel(surface, pygame.Rect(INTERNAL_W // 2 - 140, 64, 280, 124))
    cx = INTERNAL_W // 2
    draw_text(surface, "GAME OVER", cx, 78, COLORS["white"], scale=2, align="center")
    draw_text(surface, f"SCORE {score:06d}", cx, 110, COLORS["yellow"], align="center", outline=False, shadow=True)
    if new_best:
        draw_text(surface, "NEW BEST!", cx, 128, COLORS["orange"], align="center")
    else:
        draw_text(surface, f"BEST {best:06d}", cx, 128, COLORS["highlight"], align="center", outline=False, shadow=True)
    draw_text(surface, "ENTER RETRY", cx, 150, COLORS["white"], align="center")
    draw_text(surface, "ESC TITLE", cx, 164, COLORS["highlight"], align="center", outline=False, shadow=True)


def _draw_decor_jet(surface: pygame.Surface, assets: Assets, x: float, y: float, time: float) -> None:
    from game.effects import blit_glow

    flame_name = "flame_2" if int(time / 4) % 2 == 0 else "flame_1"
    flame = assets.get(flame_name)
    body = assets.get("player")
    ex, ey = ANCHORS["player"]["engine"]
    blit_glow(surface, (x + ex - 4, y + ey), 10, COLORS["orange"])
    flame_x = int(x + ex - flame.get_width())
    flame_y = int(y + ey - flame.get_height() / 2)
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
