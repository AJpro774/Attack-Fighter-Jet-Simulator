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
GAME_VERSION = "0.1.0"

# The picture is drawn at this tiny size, then stretched to the window
# so each game pixel stays a sharp square. See game.py.
INTERNAL_W = 320
INTERNAL_H = 180
WINDOW_SCALE = 4
FPS = 60

# Hitboxes are drawn in red/green when this is on.
# PowerShell:  $env:ATTACK_WING_DEBUG = "1"
# macOS/Linux: ATTACK_WING_DEBUG=1 python main.py
DEBUG = os.environ.get("ATTACK_WING_DEBUG") == "1"

# Vertical layout of the low-res screen.
HUD_H = 14
GROUND_Y = 152
TOP_Y = HUD_H + 1

# How the jet flies. Higher speed scrolls the world faster.
MIN_SPEED = 0.65
CRUISE_SPEED = 1.30
MAX_SPEED = 2.75
ACCEL = 0.028
BRAKE = 0.050
COAST = 0.020
CLIMB_SPEED = 1.45

# Where the jet sits on screen. It eases toward the right as you speed up.
PLAYER_X_MIN = 26
PLAYER_X_MAX = 108

MAX_HEALTH = 8
INVULN_FRAMES = 75
START_MISSILES = 6
MAX_MISSILES = 12
MISSILE_PICKUP = 3
HEALTH_PICKUP = 3

GUN_COOLDOWN = 6
GUN_DAMAGE = 1
BULLET_SPEED = 6.0

MISSILE_COOLDOWN = 18
MISSILE_DAMAGE = 6
MISSILE_VX = 3.6
MISSILE_TURN = 0.22
MISSILE_MAX_VY = 2.4
MISSILE_LIFE = 110

ENEMY_BULLET_DAMAGE = 1
RAM_DAMAGE = 2
MAX_ENEMY_BULLETS = 8
# Enemies hold their fire at the start so you can read the controls.
GRACE_FRAMES = 90

JET_HP = 3
JET_POINTS = 100
JET_COOLDOWN = 115
JET_BULLET_SPEED = 2.05
JET_SPREAD = 0.18

# Distance (in world pixels) between waves. It shrinks a little over time.
START_GAP = 250
MIN_GAP = 110

HINT_FRAMES = 260
DEATH_FRAMES = 55

# Pixel offsets on the jet pictures. If you redraw a PNG at a new size,
# update these so flames and bullets still come from the right spot.
# Nose: where cannon shots start, measured from the sprite's top-left.
# Engine: where the flame attaches. The player's flame is drawn to the
# left of this point; a drone's flame is drawn to the right (they face left).
PLAYER_NOSE = (32, 7)
PLAYER_ENGINE = (0, 8)
ENEMY_ENGINE = (34, 8)

# A small, fixed set of colors. Sprites, the sky, and the HUD all share it.
# Changing one entry here changes the HUD immediately. Sprite PNGs keep
# their old colors until you run:  python main.py --export-sprites
COLORS = {
    "outline": (22, 30, 42),
    "dark": (38, 52, 68),
    "steel": (96, 122, 146),
    "highlight": (214, 226, 234),
    "white": (244, 248, 252),
    "sky": (126, 196, 224),
    "sky_deep": (36, 92, 140),
    "sky_top": (24, 64, 112),
    "horizon": (236, 214, 170),
    "orange": (242, 152, 48),
    "yellow": (255, 220, 96),
    "red": (214, 72, 64),
    "green": (106, 170, 84),
    "green_dark": (48, 108, 58),
    "sand": (214, 176, 112),
    "cloud": (168, 198, 214),
}
