"""The cockpit readouts: health, speed, missiles, and score.

Drawn after the world, on top of a dark strip, so clouds never hide it.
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
        _BAR.fill((*COLORS["outline"], 210))
    surface.blit(_BAR, (0, 0))

    score = min(999999, score)
    white = COLORS["white"]

    draw_text(surface, "HP", 4, 3, white)
    pip_x = 4 + measure("HP") + 4
    pip_color = _health_color(player.health)
    for index in range(MAX_HEALTH):
        slot = (pip_x, 3, 5, 7)
        surface.fill(COLORS["dark"], slot)
        if index < player.health:
            surface.fill(pip_color, (pip_x + 1, 4, 3, 5))
        pip_x += 6

    speed_label = f"SPD {player.display_speed():03d}"
    draw_text(surface, speed_label, 78, 3, white)
    throttle = (player.speed - MIN_SPEED) / (MAX_SPEED - MIN_SPEED)
    bar_x = 78 + measure(speed_label) + 4
    surface.fill(COLORS["dark"], (bar_x, 5, 20, 4))
    surface.fill(COLORS["orange"], (bar_x, 5, max(0, int(20 * throttle)), 4))

    missile_color = COLORS["red"] if player.missiles <= 0 else white
    draw_text(surface, f"MSL {player.missiles:02d}", 168, 3, missile_color)
    draw_text(surface, f"SCORE {score:06d}", INTERNAL_W - 4, 3, COLORS["yellow"], align="right")

    if muted:
        draw_text(surface, "MUTE", INTERNAL_W - 4, HUD_H + 2, COLORS["red"], align="right")


def _health_color(health: int) -> tuple[int, int, int]:
    if health <= 2:
        return COLORS["red"]
    if health <= 4:
        return COLORS["orange"]
    return COLORS["green"]
