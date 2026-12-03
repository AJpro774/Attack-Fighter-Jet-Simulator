"""The jet you fly.

Left and right change the throttle. The world scrolls faster when you
speed up, and the jet eases forward on the screen so the speed is
something you can see, not just a number. Up and down change altitude.
The jet cannot crash into the ground; it simply won't fly any lower.
"""

from __future__ import annotations

import pygame

from game.assets import Assets
from game.effects import blit_glow
from game.settings import (
    ACCEL,
    BRAKE,
    CLIMB_SPEED,
    COAST,
    COLORS,
    CRUISE_SPEED,
    GROUND_Y,
    GUN_COOLDOWN,
    INVULN_FRAMES,
    MAX_HEALTH,
    MAX_MISSILES,
    MAX_SPEED,
    MIN_SPEED,
    MISSILE_COOLDOWN,
    PLAYER_X_MAX,
    PLAYER_X_MIN,
    START_MISSILES,
    TOP_Y,
)
from game.sprite_art import ANCHORS


class Player:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.x = 64.0
        self.y = 108.0
        self.speed = CRUISE_SPEED
        self.health = MAX_HEALTH
        self.missiles = START_MISSILES
        self.anim = 0.0
        self.invuln = 0.0
        self.flash = 0.0
        self.muzzle = 0.0
        self.gun_cd = 0.0
        self.missile_cd = 0.0
        self.exploding = False

    def update(self, up: bool, down: bool, left: bool, right: bool, dt: float) -> None:
        if self.exploding:
            return
        if up:
            self.y -= CLIMB_SPEED * dt
        if down:
            self.y += CLIMB_SPEED * dt
        if right:
            self.speed = min(MAX_SPEED, self.speed + ACCEL * dt)
        elif left:
            self.speed = max(MIN_SPEED, self.speed - BRAKE * dt)
        else:
            # Let go of the throttle and the jet settles back to a cruise.
            self.speed += (CRUISE_SPEED - self.speed) * min(1.0, COAST * dt)

        span = MAX_SPEED - MIN_SPEED
        throttle = (self.speed - MIN_SPEED) / span
        target_x = PLAYER_X_MIN + throttle * (PLAYER_X_MAX - PLAYER_X_MIN)
        self.x += (target_x - self.x) * min(1.0, 0.10 * dt)
        self.y = max(TOP_Y, min(GROUND_Y - self.height - 4, self.y))

        self.anim += dt
        self.invuln = max(0.0, self.invuln - dt)
        self.flash = max(0.0, self.flash - dt)
        self.muzzle = max(0.0, self.muzzle - dt)
        self.gun_cd = max(0.0, self.gun_cd - dt)
        self.missile_cd = max(0.0, self.missile_cd - dt)

    def wants_shot(self, firing: bool) -> bool:
        if self.exploding or not firing or self.gun_cd > 0:
            return False
        self.gun_cd = GUN_COOLDOWN
        self.muzzle = 3
        return True

    def wants_missile(self, pressed: bool) -> str:
        """Return 'fire', 'empty', or 'no'.

        'empty' means the key was pressed but the racks are bare, so the
        game can play a small click instead of launching nothing silently.
        """
        if self.exploding or not pressed or self.missile_cd > 0:
            return "no"
        if self.missiles <= 0:
            self.missile_cd = 12
            return "empty"
        self.missiles -= 1
        self.missile_cd = MISSILE_COOLDOWN
        return "fire"

    def hurt(self, amount: int) -> bool:
        """Lose health. Returns True when the jet is out of the fight."""
        if self.invuln > 0 or self.exploding:
            return False
        self.health = max(0, self.health - amount)
        self.invuln = INVULN_FRAMES
        self.flash = 8
        return self.health <= 0

    def heal(self, amount: int) -> None:
        self.health = min(MAX_HEALTH, self.health + amount)

    def add_missiles(self, amount: int) -> None:
        self.missiles = min(MAX_MISSILES, self.missiles + amount)

    def display_speed(self) -> int:
        """A made-up knots number so the HUD feels like a cockpit gauge."""
        span = MAX_SPEED - MIN_SPEED
        throttle = (self.speed - MIN_SPEED) / span
        return int(250 + throttle * 500)

    def center(self) -> tuple[float, float]:
        return (self.x + self.width / 2, self.y + self.height / 2)

    def nose(self) -> tuple[float, float]:
        ox, oy = ANCHORS["player"]["nose"]
        return (self.x + ox, self.y + oy)

    def engine(self) -> tuple[float, float]:
        ox, oy = ANCHORS["player"]["engine"]
        return (self.x + ox, self.y + oy)

    def hitbox(self) -> pygame.Rect:
        # A little smaller than the picture, so grazing a wingtip can still miss.
        inset_x = max(4, self.width // 7)
        inset_y = max(3, self.height // 6)
        return pygame.Rect(
            int(self.x) + inset_x,
            int(self.y) + inset_y,
            max(1, self.width - inset_x * 2),
            max(1, self.height - inset_y * 2),
        )

    def draw(self, surface: pygame.Surface, assets: Assets) -> None:
        if self.exploding:
            return
        # Blink while invulnerable so a hit reads clearly.
        if self.invuln > 0 and int(self.invuln) % 8 < 4:
            return
        flame = assets.get(self._flame_name())
        body = assets.flash_of("player") if self.flash > 0 else assets.get("player")
        ex, ey = self.engine()
        # Soft glow behind the flame, then the flame itself, then the jet.
        flicker = 11 if int(self.anim) % 2 == 0 else 8
        blit_glow(surface, (ex - 4, ey), flicker, COLORS["orange"])
        flame_x = int(ex - flame.get_width())
        flame_y = int(ey - flame.get_height() / 2)
        surface.blit(flame, (flame_x, flame_y))
        surface.blit(body, (int(self.x), int(self.y)))
        if self.muzzle > 0:
            nose_x, nose_y = self.nose()
            blit_glow(surface, (nose_x + 4, nose_y), 7, COLORS["yellow"])
            surface.fill(COLORS["white"], (int(nose_x), int(nose_y) - 1, 4, 2))

    def _flame_name(self) -> str:
        tick = int(self.anim / 4) % 2
        fast = self.speed > (CRUISE_SPEED + MAX_SPEED) / 2
        if fast:
            return "flame_2" if tick == 0 else "flame_1"
        return "flame_1" if tick == 0 else "flame_0"
