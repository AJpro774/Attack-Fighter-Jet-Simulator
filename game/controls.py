"""A snapshot of what the player is asking the jet to do this frame.

The real game fills this from the keyboard. The smoke test fills it
with a tiny autopilot. World.update() does not care which one it was.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Controls:
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    fire: bool = False
    missile: bool = False  # True only on the frame the button was pressed
    confirm: bool = False  # Enter / Space on menus
    pause: bool = False
    back: bool = False  # Escape
    restart: bool = False
