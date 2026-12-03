"""Cockpit readouts: a slim health bar, throttle, missile count, and score.

Drawn after the world, on a thin dark strip, so the picture stays open.
"""

from __future__ import annotations

import pygame

from game.pixelfont import draw_text, measure
from game.player import Player
from game.settings import COLORS, HUD_H, INTERNAL_W, MAX_HEALTH, MAX_SPEED, MIN_SPEED

_BAR: pygame.Surface | None = None


def draw(surface: pygame.Surface, player: Player, score: int, muted: bool) -> None:
    global _BAR
    if _BAR is None:
        _BAR = pygame.Surface((INTERNAL_W, HUD_H), pygame.SRCALPHA)
        _BAR.fill((*COLORS["ink"], 150))
        pygame.draw.line(_BAR, COLORS["orange"], (0, HUD_H - 1), (INTERNAL_W, HUD_H - 1))
    surface.blit(_BAR, (0, 0))

    score = min(999999, score)
    _heart(surface, 8, 6)
    _meter(surface, 18, 8, 70, 6, player.health / MAX_HEALTH, _health_color(player.health))

    speed_label = f"{player.display_speed():03d}"
    draw_text(surface, speed_label, 100, 7, COLORS["white"], outline=False, shadow=True)
    throttle = (player.speed - MIN_SPEED) / (MAX_SPEED - MIN_SPEED)
    _meter(surface, 100 + measure(speed_label) + 6, 9, 36, 4, throttle, COLORS["orange"])

    _missile_icon(surface, 210, 7, player.missiles > 0)
    missile_color = COLORS["red"] if player.missiles <= 0 else COLORS["white"]
    draw_text(surface, f"{player.missiles:02d}", 222, 7, missile_color, outline=False, shadow=True)

    draw_text(
        surface,
        f"{score:06d}",
        INTERNAL_W - 8,
        7,
        COLORS["yellow"],
        align="right",
        outline=False,
        shadow=True,
    )

    if muted:
        draw_text(surface, "MUTE", INTERNAL_W - 8, HUD_H + 3, COLORS["red"], align="right", outline=False, shadow=True)


def _meter(
    surface: pygame.Surface,
    x: int,
    y: int,
    width: int,
    height: int,
    amount: float,
    color: tuple[int, int, int],
) -> None:
    amount = max(0.0, min(1.0, amount))
    surface.fill(COLORS["dark"], (x, y, width, height))
    filled = int(width * amount)
    if filled > 0:
        surface.fill(color, (x, y, filled, height))
        # A one-pixel highlight along the top of the fill, like a lit edge.
        surface.fill(COLORS["white"], (x, y, filled, 1))
    pygame.draw.rect(surface, COLORS["outline"], (x, y, width, height), 1)


def _health_color(health: int) -> tuple[int, int, int]:
    if health <= 2:
        return COLORS["red"]
    if health <= 4:
        return COLORS["orange"]
    return COLORS["green"]


def _heart(surface: pygame.Surface, x: int, y: int) -> None:
    color = COLORS["red"]
    pixels = (
        (1, 0), (2, 0), (4, 0), (5, 0),
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
        (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2),
        (1, 3), (2, 3), (3, 3), (4, 3), (5, 3),
        (2, 4), (3, 4), (4, 4),
        (3, 5),
    )
    for px, py in pixels:
        surface.set_at((x + px, y + py), color)
    surface.set_at((x + 1, y + 1), COLORS["white"])


def _missile_icon(surface: pygame.Surface, x: int, y: int, armed: bool) -> None:
    body = COLORS["highlight"] if armed else COLORS["dark"]
    tip = COLORS["orange"] if armed else COLORS["outline"]
    surface.fill(body, (x, y + 2, 8, 3))
    surface.set_at((x + 8, y + 3), tip)
    surface.set_at((x + 1, y + 1), body)
    surface.set_at((x + 1, y + 5), body)
