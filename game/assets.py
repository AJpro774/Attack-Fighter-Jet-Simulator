"""Load pictures from PNG files, or draw the built-in ones.

PNG files in assets/sprites/ win. Repaint a jet in a pixel editor and the
game uses your file. If a PNG is missing, the picture is rebuilt from
game/sprite_art.py so the game still runs.
"""

from __future__ import annotations

import pygame

from game.settings import SPRITE_DIR
from game.sprite_art import build_sprites


def export_all() -> None:
    """Overwrite assets/sprites/*.png from the pictures in sprite_art.py."""
    SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    pictures = build_sprites()
    for name, surface in pictures.items():
        pygame.image.save(surface, str(SPRITE_DIR / f"{name}.png"))
    print(f"Wrote {len(pictures)} sprites into {SPRITE_DIR}")
    print("This replaces PNG files. If you painted one by hand, export again only")
    print("when you want the built-in art back.")


class Assets:
    """Every picture the game can draw, looked up by name."""

    def __init__(self) -> None:
        self.images: dict[str, pygame.Surface] = {}
        self._flash: dict[str, pygame.Surface] = {}
        painted = build_sprites()
        for name, surface in painted.items():
            self.images[name] = self._load(name, surface)
        # A PNG dropped into the folder (with no built-in picture) is still loadable.
        if SPRITE_DIR.exists():
            for path in sorted(SPRITE_DIR.glob("*.png")):
                if path.stem in self.images:
                    continue
                try:
                    self.images[path.stem] = pygame.image.load(str(path)).convert_alpha()
                except pygame.error as exc:
                    print(f"Skipping {path.name} ({exc}).")

    def _load(self, name: str, fallback: pygame.Surface) -> pygame.Surface:
        path = SPRITE_DIR / f"{name}.png"
        if path.exists():
            try:
                # convert_alpha() makes blitting faster. The window must
                # already exist, which is why Game opens it before Assets.
                return pygame.image.load(str(path)).convert_alpha()
            except pygame.error as exc:
                print(f"Could not read {path.name} ({exc}). Using the built-in art.")
        return fallback.convert_alpha()

    def get(self, name: str) -> pygame.Surface:
        try:
            return self.images[name]
        except KeyError as exc:
            raise KeyError(
                f"No sprite named {name!r}. Add it in game/sprite_art.py "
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
