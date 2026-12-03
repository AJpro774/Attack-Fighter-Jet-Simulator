"""Numbers and colors for Attack Wing.

This file does not import pygame on purpose. You can change how the
game feels here, then run it again, without hunting through the other files.

Speeds are in pixels per frame. The game targets 60 frames per second,
and multiplies speeds by dt, which is 1.0 when the computer keeps up.
"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPRITE_DIR = ROOT / "assets" / "sprites"
HIGHSCORE_PATH = ROOT / "highscore.txt"

GAME_TITLE = "Attack Wing"
GAME_VERSION = "0.2.0"

# Drawn small, then stretched with nearest-neighbor so pixels stay square.
# 480x270 is enough room for shaded sprites (see game.py).
INTERNAL_W = 480
INTERNAL_H = 270
WINDOW_SCALE = 3
FPS = 60

# Hitboxes are drawn in red/green when this is on.
# PowerShell:  $env:ATTACK_WING_DEBUG = "1"
# macOS/Linux: ATTACK_WING_DEBUG=1 python main.py
DEBUG = os.environ.get("ATTACK_WING_DEBUG") == "1"

# Vertical layout. Speeds are 1.5x the old 320-wide values so a trip
# across the screen still takes the same time.
HUD_H = 22
GROUND_Y = 228
TOP_Y = HUD_H + 4

# How the jet flies. Higher speed scrolls the world faster.
MIN_SPEED = 0.98
CRUISE_SPEED = 1.95
MAX_SPEED = 4.15
ACCEL = 0.042
BRAKE = 0.075
COAST = 0.020
CLIMB_SPEED = 2.18

# Where the jet sits on screen. It eases toward the right as you speed up.
PLAYER_X_MIN = 40
PLAYER_X_MAX = 168

MAX_HEALTH = 8
INVULN_FRAMES = 75
START_MISSILES = 6
MAX_MISSILES = 12
MISSILE_PICKUP = 3
HEALTH_PICKUP = 3

GUN_COOLDOWN = 6
GUN_DAMAGE = 1
BULLET_SPEED = 9.0

MISSILE_COOLDOWN = 18
MISSILE_DAMAGE = 6
MISSILE_VX = 5.4
MISSILE_TURN = 0.33
MISSILE_MAX_VY = 3.6
MISSILE_LIFE = 110

ENEMY_BULLET_DAMAGE = 1
RAM_DAMAGE = 2
MAX_ENEMY_BULLETS = 8
# Enemies hold their fire at the start so you can read the controls.
GRACE_FRAMES = 90

JET_HP = 3
JET_POINTS = 100
JET_COOLDOWN = 115
JET_BULLET_SPEED = 3.1
JET_SPREAD = 0.27

# Distance (in world pixels) between waves. It shrinks a little over time.
START_GAP = 375
MIN_GAP = 165

HINT_FRAMES = 90
DEATH_FRAMES = 55

# HUD and sky colors. Sprite ramps live next to the art in sprite_art.py.
# Nose and engine points are measured there too (ANCHORS), after the
# picture is cropped, so they stay lined up with the pixels.
COLORS = {
    "ink": (10, 14, 22),
    "outline": (16, 22, 34),
    "dark": (24, 32, 48),
    "steel": (96, 118, 146),
    "highlight": (186, 204, 220),
    "white": (236, 242, 248),
    "sky_top": (14, 20, 46),
    "sky_deep": (36, 72, 128),
    "sky": (92, 150, 196),
    "horizon": (255, 206, 156),
    "sun": (255, 236, 200),
    "orange": (255, 150, 64),
    "yellow": (255, 214, 120),
    "red": (220, 72, 64),
    "green": (72, 168, 96),
    "green_dark": (28, 72, 48),
    "sand": (210, 170, 120),
    "cloud": (168, 188, 208),
}
