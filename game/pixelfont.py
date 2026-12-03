"""A tiny 5x7 pixel font drawn with rectangles.

The letters are pictures, same as the jets. Drawing them ourselves means
the HUD stays blocky and crisp after the game is scaled up, and we don't
depend on a font file being installed on Windows.

Each glyph is 5 columns by 7 rows. "#" is a filled pixel, "." is empty.
The font is uppercase. draw_text() capitalizes for you.
"""

from __future__ import annotations

import pygame

from game.settings import COLORS

# One pixel of space between letters, so a character cell is 6 pixels wide.
_GLYPH_W = 5
_GLYPH_H = 7
_ADVANCE = 6

_OUTLINE = COLORS["outline"]

# Each letter is written as seven strings of five characters so you can
# redraw it by editing the pattern in place.
GLYPHS: dict[str, tuple[str, ...]] = {
    "A": (
        ".###.",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ),
    "B": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "####.",
    ),
    "C": (
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#....",
        "#...#",
        ".###.",
    ),
    "D": (
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ),
    "E": (
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#####",
    ),
    "F": (
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
    ),
    "G": (
        ".###.",
        "#...#",
        "#....",
        "#.###",
        "#...#",
        "#...#",
        ".###.",
    ),
    "H": (
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ),
    "I": (
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "#####",
    ),
    "J": (
        "..###",
        "...#.",
        "...#.",
        "...#.",
        "#..#.",
        "#..#.",
        ".##..",
    ),
    "K": (
        "#...#",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
        "#...#",
    ),
    "L": (
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#####",
    ),
    "M": (
        "#...#",
        "##.##",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ),
    "N": (
        "#...#",
        "##..#",
        "#.#.#",
        "#..##",
        "#...#",
        "#...#",
        "#...#",
    ),
    "O": (
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "P": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
        "#....",
    ),
    "Q": (
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#..#.",
        ".##.#",
    ),
    "R": (
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#.#..",
        "#..#.",
        "#...#",
    ),
    "S": (
        ".####",
        "#....",
        "#....",
        ".###.",
        "....#",
        "....#",
        "####.",
    ),
    "T": (
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ),
    "U": (
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ),
    "V": (
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
    ),
    "W": (
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#.#.#",
        "##.##",
        "#...#",
    ),
    "X": (
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        ".#.#.",
        "#...#",
        "#...#",
    ),
    "Y": (
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ),
    "Z": (
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ),
    "0": (
        ".###.",
        "#...#",
        "#..##",
        "#.#.#",
        "##..#",
        "#...#",
        ".###.",
    ),
    "1": (
        "..#..",
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ),
    "2": (
        ".###.",
        "#...#",
        "....#",
        "..##.",
        ".#...",
        "#....",
        "#####",
    ),
    "3": (
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "#...#",
        ".###.",
    ),
    "4": (
        "...#.",
        "..##.",
        ".#.#.",
        "#..#.",
        "#####",
        "...#.",
        "...#.",
    ),
    "5": (
        "#####",
        "#....",
        "####.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ),
    "6": (
        ".###.",
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        ".###.",
    ),
    "7": (
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        ".#...",
    ),
    "8": (
        ".###.",
        "#...#",
        "#...#",
        ".###.",
        "#...#",
        "#...#",
        ".###.",
    ),
    "9": (
        ".###.",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "....#",
        ".###.",
    ),
    "-": (
        ".....",
        ".....",
        ".....",
        "#####",
        ".....",
        ".....",
        ".....",
    ),
    ".": (
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        "..#..",
        "..#..",
    ),
    "!": (
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".....",
        "..#..",
        "..#..",
    ),
    "+": (
        ".....",
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
        ".....",
    ),
    "/": (
        "....#",
        "...#.",
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        "#....",
    ),
    ":": (
        ".....",
        "..#..",
        "..#..",
        ".....",
        "..#..",
        "..#..",
        ".....",
    ),
}


def _check_glyphs() -> None:
    for char, rows in GLYPHS.items():
        if len(rows) != _GLYPH_H:
            raise ValueError(f"Glyph {char!r} should be {_GLYPH_H} rows, not {len(rows)}")
        for row in rows:
            if len(row) != _GLYPH_W or any(bit not in ".#" for bit in row):
                raise ValueError(f"Glyph {char!r} has a bad row: {row!r}")


_check_glyphs()


def measure(text: str, scale: int = 1) -> int:
    """Width in pixels of a string at the given scale."""
    if not text:
        return 0
    return len(text) * _ADVANCE * scale - scale


def draw_text(
    surface: pygame.Surface,
    text: str,
    x: int,
    y: int,
    color: tuple[int, int, int],
    scale: int = 1,
    align: str = "left",
    outline: bool = True,
    shadow: bool = False,
) -> None:
    """Draw uppercase pixel text. align is 'left', 'center', or 'right'.

    outline is the chunky arcade edge. shadow is a single dark pixel,
    which reads cleaner on the HUD.
    """
    text = text.upper()
    if align == "center":
        x -= measure(text, scale) // 2
    elif align == "right":
        x -= measure(text, scale)

    for index, char in enumerate(text):
        glyph = GLYPHS.get(char)
        if glyph is None:
            # Spaces and unknown marks still take a slot so the line stays even.
            continue
        left = x + index * _ADVANCE * scale
        if shadow:
            _stamp(surface, glyph, left + scale, y + scale, _OUTLINE, scale)
        if outline:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                _stamp(surface, glyph, left + dx * scale, y + dy * scale, _OUTLINE, scale)
        _stamp(surface, glyph, left, y, color, scale)


def _stamp(
    surface: pygame.Surface,
    glyph: tuple[str, ...],
    x: int,
    y: int,
    color: tuple[int, int, int],
    scale: int,
) -> None:
    for gy, row in enumerate(glyph):
        for gx, bit in enumerate(row):
            if bit != "#":
                continue
            rect = (x + gx * scale, y + gy * scale, scale, scale)
            surface.fill(color, rect)
