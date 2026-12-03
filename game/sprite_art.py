"""Default pixel art for Attack Wing.

These pictures are drawn in code, then saved as PNG files in
assets/sprites/. A PNG in that folder always wins, so you can repaint
any sprite in Aseprite, LibreSprite, or Piskel and the game will use
your file. Run `python main.py --export-sprites` to rebuild the PNGs
from this file (that overwrites hand-painted files).

The jets are drawn as separate parts (nose, canopy, wing, tail, intake,
nozzle) so the silhouette stays a fighter instead of a blob. Other
shapes are polygons shaded with a short color ramp and a bright rim.
Change a part if you want a new silhouette, or change a ramp to recolor
the metal.
"""

from __future__ import annotations

import math
import random

import pygame

# Attachment points on the painted sprites, measured from the top-left.
# If you replace player.png with a different size, update these so the
# cannon, the flame, and a drone's flame still line up.
ANCHORS = {
    "player": {"nose": (54, 14), "engine": (2, 15)},
    "enemy_jet": {"engine": (56, 15)},
}

# Cool steel in sunlight, and a warm rim. Enemies use the red ramp with
# a cool rim so the two teams separate at a glance.
STEEL = [
    (18, 24, 36),
    (36, 48, 68),
    (58, 76, 100),
    (88, 110, 138),
    (124, 148, 172),
    (168, 190, 208),
    (214, 228, 240),
]
RED = [
    (42, 14, 22),
    (86, 22, 34),
    (132, 32, 44),
    (176, 48, 54),
    (214, 84, 74),
    (236, 138, 116),
    (255, 198, 176),
]
WARM = (255, 168, 88)
COOL = (186, 214, 232)
INK = (10, 14, 22)
CANOPY = [(8, 28, 48), (20, 72, 108), (42, 132, 174), (110, 198, 224), (214, 244, 255)]
AMBER = [(58, 26, 8), (128, 64, 14), (196, 118, 28), (236, 176, 64), (255, 228, 170)]
GRASS = [(22, 58, 40), (36, 86, 52), (58, 120, 68), (96, 156, 86), (168, 196, 120)]
SOIL = [(48, 36, 26), (86, 62, 40), (128, 96, 62), (176, 142, 96)]


def build_sprites() -> dict[str, pygame.Surface]:
    """Every default picture, keyed by the PNG filename."""
    sprites = {
        "player": _jet(enemy=False),
        "enemy_jet": _jet(enemy=True),
        "tank": _tank(),
        "radar": _radar(),
        "missile": _missile(),
        "bullet_player": _bolt((255, 244, 210), (255, 196, 64), (255, 112, 40)),
        "bullet_enemy": _bolt((255, 186, 170), (220, 64, 58), (120, 24, 32)),
        "flame_0": _flame(10),
        "flame_1": _flame(14),
        "flame_2": _flame(18),
        "pickup_health": _pickup("health"),
        "pickup_missile": _pickup("missile"),
        "tree": _tree(),
        "bush": _bush(),
        "rock": _rock(),
        "cloud_0": _cloud(72, 26, 1),
        "cloud_1": _cloud(40, 16, 2),
        "cloud_2": _cloud(96, 30, 3),
    }
    for index in range(5):
        sprites[f"explosion_{index}"] = _explosion(index)
    # Remember where the nose and engine ended up after cropping.
    _measure_anchors(sprites["player"], "player", facing=1)
    _measure_anchors(sprites["enemy_jet"], "enemy_jet", facing=-1)
    return sprites


def _measure_anchors(surface: pygame.Surface, name: str, facing: int) -> None:
    """Find the nose and the engine from the painted pixels, so they track the art."""
    w, h = surface.get_size()
    filled = []
    for y in range(h):
        for x in range(w):
            if surface.get_at((x, y)).a > 20:
                filled.append((x, y))
    if not filled:
        return
    mid = [p for p in filled if h * 0.35 < p[1] < h * 0.7]
    band = mid or filled
    if facing > 0:
        nose = max(band, key=lambda p: p[0])
        engine = min(band, key=lambda p: p[0])
        ANCHORS[name]["nose"] = nose
        ANCHORS[name]["engine"] = engine
    else:
        engine = max(band, key=lambda p: p[0])
        ANCHORS[name]["engine"] = (engine[0] + 1, engine[1])


# --- pixel helpers ---------------------------------------------------------

def _blank(w: int, h: int) -> list[list[tuple[int, int, int, int] | None]]:
    return [[None for _ in range(w)] for _ in range(h)]


def _mask(w: int, h: int) -> list[list[bool]]:
    return [[False] * w for _ in range(h)]


def _inside(mask: list[list[bool]], x: int, y: int) -> bool:
    return 0 <= y < len(mask) and 0 <= x < len(mask[0]) and mask[y][x]


def _fill_ellipse(mask: list[list[bool]], cx: float, cy: float, rx: float, ry: float) -> None:
    h, w = len(mask), len(mask[0])
    for y in range(h):
        for x in range(w):
            if rx > 0 and ry > 0 and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                mask[y][x] = True


def _fill_poly(mask: list[list[bool]], pts: list[tuple[float, float]]) -> None:
    h, w = len(mask), len(mask[0])
    ys = [p[1] for p in pts]
    y_start = max(0, int(min(ys)))
    y_end = min(h - 1, int(max(ys)))
    for y in range(y_start, y_end + 1):
        xs: list[float] = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if ((y1 <= y < y2) or (y2 <= y < y1)) and y2 != y1:
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(round(xs[i]), round(xs[i + 1]) + 1):
                if 0 <= x < w:
                    mask[y][x] = True


def _mix(a: tuple[int, ...], b: tuple[int, ...], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _edge(mask: list[list[bool]], x: int, y: int) -> bool:
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if not _inside(mask, x + dx, y + dy):
            return True
    return False


def _shade(mask: list[list[bool]], ramp: list[tuple[int, int, int]], rim: tuple[int, int, int]) -> list[list]:
    """Light from the upper right, with a colored rim on the lit edge."""
    h, w = len(mask), len(mask[0])
    img = _blank(w, h)
    for x in range(w):
        column = [y for y in range(h) if mask[y][x]]
        if not column:
            continue
        top, bot = column[0], column[-1]
        for y in column:
            t = 0 if bot == top else (y - top) / (bot - top)
            light = (1 - t) * 0.78 + 0.1
            if x > w * 0.62:
                light += 0.07
            sun = y <= top + 1 or (_edge(mask, x, y) and not _inside(mask, x + 1, y - 1))
            if sun:
                light += 0.2
            light = max(0.0, min(1.0, light))
            idx = round(light * (len(ramp) - 1))
            color = ramp[idx]
            if _edge(mask, x, y):
                color = _mix(color, rim, 0.72) if sun else _mix(INK, ramp[1], 0.4)
            img[y][x] = (*color, 255)
    return img


def _paint_glass(img, mask, cx: float, cy: float, rx: float, ry: float, ramp: list[tuple[int, int, int]]) -> None:
    h, w = len(img), len(img[0])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy > 1:
                continue
            light = max(0.0, min(1.0, 0.15 + (1 - (dy + 1) / 2) * 0.7 + max(0, dx) * 0.25))
            idx = round(light * (len(ramp) - 1))
            img[y][x] = (*ramp[idx], 255)
    sx, sy = int(cx + rx * 0.2), int(cy - ry * 0.35)
    if _inside(mask, sx, sy):
        img[sy][sx] = (248, 252, 255, 255)


def _crop(img) -> list[list]:
    h, w = len(img), len(img[0])
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if img[y][x] is not None:
                xs.append(x)
                ys.append(y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return [row[x0 : x1 + 1] for row in img[y0 : y1 + 1]]


def _surface(img) -> pygame.Surface:
    h, w = len(img), len(img[0])
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            pixel = img[y][x]
            if pixel is not None:
                surface.set_at((x, y), pixel)
    return surface


def _flip_mask(mask: list[list[bool]]) -> list[list[bool]]:
    return [row[::-1] for row in mask]


# --- sprites ---------------------------------------------------------------

def _part_grid(w: int, h: int) -> list[list[str]]:
    return [["."] * w for _ in range(h)]


def _stamp(grid: list[list[str]], x: int, y: int, part: str) -> None:
    if 0 <= y < len(grid) and 0 <= x < len(grid[0]) and part != ".":
        grid[y][x] = part


def _stamp_rect(grid: list[list[str]], x0: int, y0: int, x1: int, y1: int, part: str) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            _stamp(grid, x, y, part)


def _stamp_poly(grid: list[list[str]], pts: list[tuple[float, float]], part: str) -> None:
    h = len(grid)
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(h - 1, int(max(ys))) + 1):
        xs: list[float] = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if ((y1 <= y < y2) or (y2 <= y < y1)) and y2 != y1:
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(round(xs[i]), round(xs[i + 1]) + 1):
                _stamp(grid, x, y, part)


def _stamp_ellipse(
    grid: list[list[str]], cx: float, cy: float, rx: float, ry: float, part: str, y_max: int | None = None
) -> None:
    h, w = len(grid), len(grid[0])
    for y in range(h):
        if y_max is not None and y > y_max:
            continue
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                _stamp(grid, x, y, part)


def _player_parts() -> list[list[str]]:
    """F-16-like side view. Nose points right. Parts stay thin on purpose."""
    g = _part_grid(68, 30)
    # Slim fuselage, only about five pixels tall.
    _stamp_rect(g, 8, 12, 52, 16, "F")
    for i, x in enumerate(range(53, 65)):
        inset = min(2, i // 4)
        _stamp_rect(g, x, 12 + inset, x, 16 - inset, "N")
    _stamp(g, 64, 14, "N")
    # Bubble canopy forward of the wing, sitting on the spine.
    _stamp_ellipse(g, 45, 10, 7, 5, "C", y_max=12)
    # Single vertical tail, swept back toward the nozzle.
    _stamp_poly(g, [(17, 12), (12, 12), (6, 2), (9, 1), (13, 7), (16, 12)], "T")
    # Swept wing, kept thin so it doesn't become a belly.
    _stamp_poly(g, [(46, 16), (32, 16), (20, 22), (24, 23), (36, 18), (48, 17)], "W")
    # Chin intake. The front lip is a black mouth (see the shader).
    _stamp_rect(g, 36, 17, 50, 21, "I")
    # Engine nozzle, then the stabilator so the tailplane stays visible.
    _stamp_rect(g, 3, 13, 8, 16, "Z")
    _stamp_poly(g, [(1, 14), (10, 13), (12, 15), (2, 17)], "H")
    # One small missile on a pylon under the wing.
    _stamp_rect(g, 30, 21, 30, 22, "W")
    _stamp_rect(g, 26, 22, 38, 23, "M")
    _stamp(g, 39, 22, "M")
    return g


def _drone_parts() -> list[list[str]]:
    """Twin-tail unmanned jet, nose right. No cockpit glass, just a sensor."""
    g = _part_grid(68, 32)
    _stamp_rect(g, 12, 13, 46, 17, "F")
    for i, x in enumerate(range(47, 66)):
        inset = min(2, i // 6)
        _stamp_rect(g, x, 13 + inset, x, 17 - inset, "N")
    _stamp(g, 65, 15, "N")
    # Long chine from the nose into the wing, the Flanker/F-22 line.
    _stamp_poly(g, [(54, 13), (40, 10), (30, 14), (38, 15), (50, 14)], "F")
    # Cranked delta wing.
    _stamp_poly(g, [(48, 17), (34, 17), (18, 26), (23, 27), (32, 20), (50, 18)], "W")
    # Two thin tails, offset so both show in side view.
    _stamp_poly(g, [(20, 13), (16, 13), (11, 2), (13, 1), (17, 8), (19, 13)], "T")
    _stamp_poly(g, [(25, 13), (21, 12), (17, 3), (19, 2), (22, 9), (24, 13)], "T")
    # Twin nozzles, then the tailplanes so they aren't buried in the pipes.
    _stamp_rect(g, 3, 13, 9, 17, "Z")
    _stamp_poly(g, [(1, 12), (12, 11), (12, 13), (2, 14)], "H")
    _stamp_poly(g, [(1, 17), (12, 16), (12, 18), (2, 19)], "H")
    # Sensor turret instead of a canopy. One pixel of it is a red lens.
    _stamp_ellipse(g, 50, 12, 3, 2.4, "S", y_max=14)
    # Missile tucked against the wing, not floating under it.
    _stamp_rect(g, 34, 21, 34, 22, "W")
    _stamp_rect(g, 28, 22, 42, 23, "M")
    _stamp(g, 43, 22, "M")
    return g


def _shade_fighter(grid: list[list[str]], enemy: bool) -> list[list]:
    """Color a part map. Top edges catch the sun. Bellies stay dark."""
    h, w = len(grid), len(grid[0])
    blue = (64, 104, 148)
    img: list[list] = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            part = grid[y][x]
            if part == ".":
                continue
            above = y == 0 or grid[y - 1][x] == "."
            below = y == h - 1 or grid[y + 1][x] == "."
            if part == "C":
                # Glass: dark frame along the bottom, bright highlight up front.
                if below or grid[y + 1][x] != "C":
                    color = (12, 28, 48)
                elif above:
                    color = (220, 246, 255)
                else:
                    color = CANOPY[2] if x > 44 else CANOPY[1]
            elif part == "S":
                color = (8, 8, 12) if not above else (180, 32, 36)
            elif part == "Z":
                # Open nozzle: black throat, bright metal lip.
                color = (8, 8, 12) if x < 5 else (STEEL[5] if not enemy else (70, 24, 28))
            elif part == "I":
                # The open mouth of the intake is the end nearer the nose.
                color = (6, 8, 12) if x > 46 else (STEEL[2] if not enemy else (28, 10, 16))
            elif part == "M":
                color = (210, 214, 220) if y % 2 == 0 else (90, 96, 108)
                if x > 34:
                    color = (255, 196, 90)
            else:
                ramp = RED if enemy else STEEL
                # 0 at the top of this column of the same part, 1 at the bottom.
                top = y
                while top > 0 and grid[top - 1][x] == part:
                    top -= 1
                bot = y
                while bot + 1 < h and grid[bot + 1][x] == part:
                    bot += 1
                t = 0 if bot == top else (y - top) / (bot - top)
                idx = min(len(ramp) - 1, int((1 - t) * (len(ramp) - 2) + 1))
                color = ramp[idx]
                if enemy and t > 0.55:
                    color = (12, 8, 12)
                elif not enemy and t < 0.45 and ((x // 5) + (y // 3)) % 4 == 0:
                    color = _mix(color, blue, 0.55)
                if above:
                    color = _mix(color, WARM if not enemy else (220, 64, 56), 0.7)
                elif below:
                    color = _mix(color, INK, 0.45)
            # One-pixel ink edge on the silhouette, except the lit top.
            neighbor_empty = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= ny < h and 0 <= nx < w) or grid[ny][nx] == ".":
                    neighbor_empty = True
                    break
            if neighbor_empty and not above and part not in "CS":
                color = _mix(color, INK, 0.55)
            img[y][x] = (*color, 255)
    if not enemy:
        for y in range(1, h):
            for x in range(w):
                if grid[y][x] == "C" and grid[y - 1][x] == "." and x >= 46:
                    img[y][x] = (248, 252, 255, 255)
    return img


def _jet(enemy: bool) -> pygame.Surface:
    # Shade while the nose still points right, then mirror the drone so
    # its light (from the upper right) stays consistent after the flip.
    grid = _drone_parts() if enemy else _player_parts()
    img = _shade_fighter(grid, enemy)
    if enemy:
        img = [row[::-1] for row in img]
    return _surface(_crop(img))


def _tank() -> pygame.Surface:
    w, h = 46, 24
    mask = _mask(w, h)
    _fill_poly(mask, [(4, 12), (40, 12), (42, 16), (40, 19), (4, 19), (2, 16)])
    _fill_ellipse(mask, 24, 11, 8, 5)
    _fill_poly(mask, [(2, 10), (16, 9), (16, 12), (2, 12)])  # barrel, points left
    _fill_poly(mask, [(3, 18), (42, 18), (42, 22), (3, 22)])
    img = _shade(mask, STEEL, WARM)
    # Red turret band so a tank isn't just a gray rock.
    for y in range(8, 14):
        for x in range(18, 30):
            if _inside(mask, x, y) and img[y][x]:
                img[y][x] = (*_mix(img[y][x][:3], RED[3], 0.55), 255)
    for x in range(6, 40, 7):
        if _inside(mask, x, 20):
            img[20][x] = (28, 32, 40, 255)
            if _inside(mask, x + 1, 20):
                img[20][x + 1] = (160, 170, 180, 255)
    return _surface(_crop(img))


def _radar() -> pygame.Surface:
    w, h = 28, 34
    mask = _mask(w, h)
    _fill_ellipse(mask, 14, 10, 10, 6)
    _fill_poly(mask, [(12, 14), (16, 14), (16, 26), (12, 26)])
    _fill_poly(mask, [(6, 26), (22, 26), (24, 32), (4, 32)])
    img = _shade(mask, STEEL, COOL)
    # Dish interior is darker, with a small cyan lamp.
    _fill_ellipse_color(img, mask, 14, 11, 6, 3, (24, 44, 64, 255))
    img[10][16] = (140, 230, 255, 255)
    img[10][17] = (230, 250, 255, 255)
    return _surface(_crop(img))


def _fill_ellipse_color(img, mask, cx, cy, rx, ry, color) -> None:
    h, w = len(img), len(img[0])
    for y in range(h):
        for x in range(w):
            if mask[y][x] and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                img[y][x] = color


def _missile() -> pygame.Surface:
    w, h = 22, 9
    mask = _mask(w, h)
    _fill_poly(mask, [(2, 3), (16, 2), (20, 4), (16, 6), (2, 5)])
    _fill_poly(mask, [(2, 1), (6, 1), (4, 4), (1, 4)])
    _fill_poly(mask, [(2, 7), (6, 7), (4, 4), (1, 5)])
    img = _shade(mask, STEEL, WARM)
    for x in range(10, 13):
        for y in range(3, 6):
            if _inside(mask, x, y):
                img[y][x] = (255, 150, 48, 255)
    img[4][19] = (255, 236, 200, 255)
    return _surface(_crop(img))


def _bolt(core, mid, tail) -> pygame.Surface:
    w, h = 9, 4
    img = _blank(w, h)
    pixels = {
        (7, 1): core, (8, 1): core, (8, 2): core, (7, 2): core,
        (5, 1): mid, (6, 1): mid, (6, 2): mid, (5, 2): mid,
        (3, 1): mid, (4, 2): mid,
        (1, 1): tail, (2, 2): tail, (0, 2): tail,
    }
    for (x, y), color in pixels.items():
        img[y][x] = (*color, 255)
    return _surface(_crop(img))


def _flame(length: int) -> pygame.Surface:
    """Afterburner. The bright end is on the right, against the nozzle."""
    h = 9
    img = _blank(length, h)
    cy = 4
    for x in range(length):
        t = x / max(1, length - 1)
        reach = 1 + int((1 - t) * 3.2 + (0.4 if x % 3 == 0 else 0))
        for y in range(cy - reach, cy + reach + 1):
            if not (0 <= y < h):
                continue
            band = abs(y - cy) / max(1, reach)
            if t > 0.72:
                color = (255, 248, 230)
            elif t > 0.45:
                color = (255, 210, 90)
            elif t > 0.2:
                color = (255, 140, 40)
            else:
                color = (200, 70, 28)
            if band > 0.65:
                color = _mix(color, (120, 40, 24), 0.45)
            img[y][x] = (*color, 255 if band < 0.85 else 180)
    return _surface(img)


def _explosion(frame: int) -> pygame.Surface:
    size = 28
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    cx = cy = size // 2
    # Each frame is a step of the same burst: core, fireball, ring, breakup, smoke.
    profiles = [
        (3, (255, 244, 210), (255, 180, 60), 0),
        (6, (255, 220, 140), (255, 110, 40), 2),
        (10, (255, 170, 70), (200, 50, 36), 6),
        (12, (255, 120, 50), (90, 30, 28), 10),
        (11, (150, 160, 170), (70, 78, 90), 14),
    ]
    radius, core, edge, smoke = profiles[frame]
    rng = random.Random(10 + frame)
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - cx, y - cy)
            if d > radius + 1.4:
                continue
            t = d / max(0.1, radius)
            if frame < 4 and t < 0.35:
                color = core
                alpha = 255
            elif t < 1:
                color = _mix(core, edge, t)
                alpha = 255 if t < 0.85 else 160
            else:
                color = edge
                alpha = 90
            # Break the circle so it isn't a perfect coin.
            if rng.random() < 0.15 and t > 0.5:
                continue
            surface.set_at((x, y), (*color, alpha))
    if smoke:
        for i in range(6):
            ang = rng.random() * math.tau
            dist = smoke * 0.4 + rng.random() * 4
            px = int(cx + math.cos(ang) * dist)
            py = int(cy + math.sin(ang) * dist * 0.7)
            if 0 <= px < size and 0 <= py < size:
                surface.set_at((px, py), (180, 188, 196, 140))
    return surface


def _cloud(w: int, h: int, seed: int) -> pygame.Surface:
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    rng = random.Random(seed)
    blobs = []
    count = 4 if w < 50 else 6
    for _ in range(count):
        blobs.append((
            rng.randint(w // 5, w - w // 5),
            rng.randint(h // 3, h // 2 + 2),
            rng.randint(w // 7, w // 4),
            rng.randint(h // 4, h // 3),
        ))
    for y in range(h):
        for x in range(w):
            best = 0.0
            height = 0.0
            for cx, cy, rx, ry in blobs:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1:
                    cover = 1 - d
                    best = max(best, cover)
                    height = max(height, 1 - (y - (cy - ry)) / max(1, ry * 2))
            if best <= 0:
                continue
            light = max(0.0, min(1.0, height))
            color = _mix((138, 160, 184), (246, 250, 255), light)
            alpha = int(230 * min(1.0, best * 1.6))
            if alpha < 8:
                continue
            current = surface.get_at((x, y))
            if alpha >= current.a:
                surface.set_at((x, y), (*color, alpha))
    return surface


def _tree() -> pygame.Surface:
    w, h = 22, 28
    mask = _mask(w, h)
    _fill_ellipse(mask, 11, 10, 9, 8)
    _fill_poly(mask, [(9, 16), (13, 16), (13, 24), (9, 24)])
    _fill_ellipse(mask, 11, 25, 5, 2)
    img = _shade(mask, GRASS, (210, 220, 150))
    for y in range(16, 25):
        for x in range(9, 14):
            if mask[y][x]:
                img[y][x] = (*SOIL[1 if (x + y) % 2 else 2], 255)
    return _surface(_crop(img))


def _bush() -> pygame.Surface:
    mask = _mask(16, 12)
    _fill_ellipse(mask, 8, 6, 7, 5)
    return _surface(_crop(_shade(mask, GRASS, (200, 214, 140))))


def _rock() -> pygame.Surface:
    mask = _mask(16, 12)
    _fill_poly(mask, [(2, 8), (5, 3), (11, 2), (14, 6), (12, 10), (4, 10)])
    return _surface(_crop(_shade(mask, SOIL, WARM)))


def _pickup(kind: str) -> pygame.Surface:
    w, h = 14, 12
    mask = _mask(w, h)
    _fill_poly(mask, [(2, 2), (11, 2), (12, 4), (11, 10), (2, 10), (1, 4)])
    img = _shade(mask, STEEL, WARM)
    if kind == "health":
        for x in range(6, 8):
            for y in range(4, 9):
                img[y][x] = (255, 96, 88, 255)
        for x in range(4, 10):
            img[6][x] = (255, 96, 88, 255)
    else:
        img[6][3] = (255, 220, 120, 255)
        for x in range(5, 10):
            img[5][x] = (200, 210, 220, 255)
            img[6][x] = (120, 132, 148, 255)
    return _surface(_crop(img))


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((32, 32))
    pictures = build_sprites()
    print(f"{len(pictures)} sprites")
    for sprite_name, sprite in pictures.items():
        print(f"  {sprite_name:16} {sprite.get_width():3} x {sprite.get_height()}")
    print("anchors", ANCHORS)
