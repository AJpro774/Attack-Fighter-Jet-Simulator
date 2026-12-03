"""Load pictures from PNG files, or build them from the pixel grids.

PNG files in assets/sprites/ win over the grids. That way you can repaint
a jet in a pixel editor without touching Python. If a PNG is missing, the
game rebuilds that picture from game/sprite_art.py so it still runs.
"""

from __future__ import annotations

import pygame

from game.settings import SPRITE_DIR
from game.sprite_art import GRIDS, PALETTE


def surface_from_grid(rows: list[str]) -> pygame.Surface:
    """Turn a text picture into a pygame image with real transparency."""
    height = len(rows)
    width = len(rows[0])
    # SRCALPHA lets "." stay see-through instead of becoming a black box.
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            color = PALETTE[char]
            if color is None:
                continue
            surface.set_at((x, y), (*color, 255))
    return surface


def export_all() -> None:
    """Overwrite assets/sprites/*.png using the grids in sprite_art.py."""
    SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    for name, rows in GRIDS.items():
        path = SPRITE_DIR / f"{name}.png"
        pygame.image.save(surface_from_grid(rows), str(path))
    print(f"Wrote {len(GRIDS)} sprites into {SPRITE_DIR}")
    print("This replaces PNG files. If you had edited one by hand, export again only")
    print("after copying your edit back into the grid, or it will be overwritten.")


class Assets:
    """Every picture the game can draw, looked up by name."""

    def __init__(self) -> None:
        self.images: dict[str, pygame.Surface] = {}
        self._flash: dict[str, pygame.Surface] = {}
        for name, rows in GRIDS.items():
            self.images[name] = self._load(name, rows)
        # A PNG dropped into the folder (with no grid yet) is still loadable.
        if SPRITE_DIR.exists():
            for path in sorted(SPRITE_DIR.glob("*.png")):
                if path.stem in self.images:
                    continue
                try:
                    self.images[path.stem] = pygame.image.load(str(path)).convert_alpha()
                except pygame.error as exc:
                    print(f"Skipping {path.name} ({exc}).")

    def _load(self, name: str, rows: list[str]) -> pygame.Surface:
        path = SPRITE_DIR / f"{name}.png"
        if path.exists():
            try:
                # convert_alpha() makes blitting faster. The window must
                # already exist, which is why Game opens it before Assets.
                return pygame.image.load(str(path)).convert_alpha()
            except pygame.error as exc:
                print(f"Could not read {path.name} ({exc}). Using the pixel grid.")
        return surface_from_grid(rows).convert_alpha()

    def get(self, name: str) -> pygame.Surface:
        try:
            return self.images[name]
        except KeyError as exc:
            raise KeyError(
                f"No sprite named {name!r}. Add it to game/sprite_art.py "
                f"or drop in assets/sprites/{name}.png."
            ) from exc

    def flipped(self, name: str) -> pygame.Surface:
        """A left-right mirror, cached so drones can reuse the player's flames."""
        key = name + ".flip"
        cached = self.images.get(key)
        if cached is None:
            cached = pygame.transform.flip(self.get(name), True, False)
            self.images[key] = cached
        return cached

    def flash_of(self, name: str) -> pygame.Surface:
        """A white copy of a sprite, used for a frame when something is hit.

        The mask keeps the original shape, including transparent pixels,
        so the jet flashes white instead of turning into a white rectangle.
        """
        cached = self._flash.get(name)
        if cached is None:
            image = self.get(name)
            mask = pygame.mask.from_surface(image)
            cached = mask.to_surface(
                setcolor=(255, 255, 255, 255),
                unsetcolor=(0, 0, 0, 0),
            )
            self._flash[name] = cached
        return cached
