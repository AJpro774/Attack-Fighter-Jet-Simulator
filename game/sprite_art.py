"""Pixel pictures for Attack Wing, drawn as text grids.

How to edit a sprite
--------------------
Each string is one row of pixels. Every row in a picture must be the
same width. Characters map to the palette below. "." is empty air.

After you change a picture, rebuild the PNG files the game loads:

    python main.py --export-sprites

You can also draw over the PNG in assets/sprites/ with a pixel editor
(Piskel, LibreSprite, Aseprite, or Paint — keep the background transparent).
If a PNG exists, the game uses it and ignores the grid until you export again.

Check this file without starting the game:

    python -m game.sprite_art
"""

from __future__ import annotations

from game.settings import COLORS

# 16 colors, including transparent. Keep new pictures inside this set
# so the game looks like it was drawn with one box of pencils.
PALETTE: dict[str, tuple[int, int, int] | None] = {
    ".": None,
    "o": COLORS["outline"],
    "d": COLORS["dark"],
    "b": COLORS["steel"],
    "h": COLORS["highlight"],
    "w": COLORS["white"],
    "c": COLORS["sky"],
    "n": COLORS["sky_deep"],
    "f": COLORS["orange"],
    "y": COLORS["yellow"],
    "r": COLORS["red"],
    "g": COLORS["green"],
    "G": COLORS["green_dark"],
    "s": COLORS["sand"],
    "a": COLORS["cloud"],
}

# The player's jet faces right. The nose is the right edge, the engine
# the left edge. Flame pictures are drawn just behind the engine.
PLAYER = [
    "....o.............................",
    "...oho............................",
    "..ohhho................oco........",
    ".ohbbho..............ocnnco.......",
    ".obbbbo.............ochhhco.......",
    "...ohhhhhhhhhbbbbbbbbbbbo.........",
    ".ohbbbbbbbbbbbbbbbbbbbbbbbbo......",
    "obbbbbbbbbbbbbbbbbbbbbbbbbbbbbbo..",
    "ooddddddddddddddddddddddddddddo...",
    "oodddddddddddddddddddddo..........",
    "...odddddddddddddddo..............",
    ".....odddddddddddo................",
    ".......odddddddo..................",
]

# Drones face left, toward the player.
ENEMY_JET = [
    ".............................o....",
    "............................oho...",
    "........oyo................ohhho..",
    ".......oyffyo..............ohrrho.",
    ".......oyhhhyo.............orrrro.",
    ".........orrrrrrrrrrrhhhhhhhhho...",
    "......orrrrrrrrrrrrrrrrrrrrrrrrho.",
    "..orrrrrrrrrrrrrrrrrrrrrrrrrrrrrro",
    "...oddddddddddddddddddddddddddddoo",
    "..........odddddddddddddddddddddoo",
    "..............odddddddddddddddo...",
    "................odddddddddddo.....",
    "..................odddddddo.......",
]

TANK = [
    "...orrrro...............",
    "rrorhhhhhro.............",
    ".orrrrrrrrro............",
    "orrrrrrrrrrrro..........",
    "odddddddddddddo.........",
    "oooooooooooooooo........",
    "o..o..o..o..o..o........",
    ".oo..oo....oo..oo.......",
]

RADAR = [
    ".....oooo.....",
    "...oohhhhho...",
    "..ohhbbbbhho..",
    "..ohbbbbbbho..",
    "...obbbbbo....",
    ".....oooo.....",
    "......oo......",
    "......oo......",
    "....oooooo....",
    "...odddddo....",
    "..odddddddo...",
]

BULLET_PLAYER = [
    ".yyy.",
    "yyyyy",
    ".yyy.",
]

BULLET_ENEMY = [
    ".rr.",
    "rrrr",
    "rrrr",
    ".rr.",
]

MISSILE = [
    ".....ossso.....",
    "...osbbbbso....",
    ".oyybbbbbbbbbo.",
    "oybbbbbbbbbbbbo",
    ".oyybbbbbbbbbo.",
    "...osbbbbso....",
    ".....ossso.....",
]

# Flames are separate so you can redraw the jet without redoing the fire.
# The bright end (f / y) sits against the engine.
FLAME_0 = [
    "...y..",
    "..yyy.",
    ".yyyyf",
    "..yyy.",
    "...y..",
]

FLAME_1 = [
    "..yy..",
    ".yyyy.",
    "yyyyff",
    ".yyyy.",
    "..yy..",
]

FLAME_2 = [
    ".yyy..",
    "yyyyy.",
    "yyyfff",
    "yyyyy.",
    ".yyy..",
]

EXPLOSION_0 = [
    "............",
    "............",
    "............",
    ".....yy.....",
    "....ywwy....",
    ".....yy.....",
    "............",
    "............",
    "............",
    "............",
    "............",
    "............",
]

EXPLOSION_1 = [
    "............",
    "............",
    "....yyyy....",
    "...yffffy...",
    "..yfwwwwfy..",
    "..yffwwffy..",
    "...yffffy...",
    "....yyyy....",
    "............",
    "............",
    "............",
    "............",
]

EXPLOSION_2 = [
    "............",
    "...yy..yy...",
    "..yffffffy..",
    ".yffrrrrffy.",
    ".yfrwwwwrfy.",
    ".yffrwwrffy.",
    ".yffrrrrffy.",
    "..yffffffy..",
    "...yyffyy...",
    ".....yy.....",
    "............",
    "............",
]

EXPLOSION_3 = [
    "............",
    "..rr....rr..",
    ".rff....ffr.",
    ".rf.yyyy.fr.",
    "rf.y....y.fr",
    "rf.y.ww.y.fr",
    "rf.y....y.fr",
    ".rf.yyyy.fr.",
    ".rff....ffr.",
    "..rr....rr..",
    "............",
    "............",
]

EXPLOSION_4 = [
    "............",
    "..aa....aa..",
    ".a..a..a..a.",
    "a...a..a...a",
    ".a...aa...a.",
    "....aaaa....",
    ".a...aa...a.",
    "a...a..a...a",
    ".a..a..a..a.",
    "..aa....aa..",
    "............",
    "............",
]

CLOUD_0 = [
    "....wwww......",
    "..wwaaaaww....",
    ".waawwwwwaaw..",
    "wwwwwwwwwwww..",
    ".wwwwwwwwww...",
]

CLOUD_1 = [
    "...wwww..",
    ".wwaaaaw.",
    "wwwwwwwww",
    ".wwwwwww.",
]

CLOUD_2 = [
    "......wwwww.......",
    "...wwwaaaawww.....",
    ".wwwwwwwwwwwwww...",
    "wwwwwwwwwwwwwwww..",
    ".wwwwwwwwwwwwww...",
    "....wwwwwwww......",
]

TREE = [
    ".....oggo......",
    "...ogggggo.....",
    "..ogggggggo....",
    ".ogggGgGgggo...",
    "ogggggggggggo..",
    "ogggggggggggo..",
    ".ogggGgGgggo...",
    "..ogggggggo....",
    "....oggggo.....",
    "......odo......",
    "......odo......",
    "......odo......",
    "......odo......",
    ".....osdo......",
    "....ossso......",
    "...osssso......",
]

BUSH = [
    "...oggo....",
    ".ogggggo...",
    "ogggGgGggo.",
    "ogggggggggo",
    ".ogggGgGgo.",
    "..ogggggo..",
    "....oGo....",
]

ROCK = [
    "...ssss...",
    "..ssooss..",
    ".ssddddss.",
    "ssddddddss",
    ".ssddddss.",
    "..ssssss..",
]

PICKUP_HEALTH = [
    "...rrr...",
    "...rrr...",
    "rrrrrrrrr",
    "rrwwwwwrr",
    "rrrrrrrrr",
    "...rrr...",
    "...rrr...",
]

PICKUP_MISSILE = [
    "osssoooosso",
    "osyyyyyyyso",
    "osysssssyso",
    "oyyssssssyo",
    "osysssssyso",
    "osyyyyyyyso",
    "osssoooosso",
]

# The name is the PNG filename. Add a key here and the exporter will
# write assets/sprites/<name>.png.
GRIDS: dict[str, list[str]] = {
    "player": PLAYER,
    "enemy_jet": ENEMY_JET,
    "tank": TANK,
    "radar": RADAR,
    "bullet_player": BULLET_PLAYER,
    "bullet_enemy": BULLET_ENEMY,
    "missile": MISSILE,
    "flame_0": FLAME_0,
    "flame_1": FLAME_1,
    "flame_2": FLAME_2,
    "explosion_0": EXPLOSION_0,
    "explosion_1": EXPLOSION_1,
    "explosion_2": EXPLOSION_2,
    "explosion_3": EXPLOSION_3,
    "explosion_4": EXPLOSION_4,
    "cloud_0": CLOUD_0,
    "cloud_1": CLOUD_1,
    "cloud_2": CLOUD_2,
    "tree": TREE,
    "bush": BUSH,
    "rock": ROCK,
    "pickup_health": PICKUP_HEALTH,
    "pickup_missile": PICKUP_MISSILE,
}


def validate() -> None:
    """Raise ValueError if a picture is ragged or uses an unknown color."""
    problems: list[str] = []
    for name, rows in GRIDS.items():
        if not rows:
            problems.append(f"Sprite {name!r} is empty")
            continue
        width = len(rows[0])
        for index, row in enumerate(rows):
            if len(row) != width:
                problems.append(
                    f"Sprite {name!r} row {index} is {len(row)} pixels, expected {width}: {row!r}"
                )
            for char in row:
                if char not in PALETTE:
                    problems.append(f"Sprite {name!r} row {index} uses unknown color {char!r}")
    if problems:
        raise ValueError("Sprite grids need a fix:\n" + "\n".join(problems))


validate()


if __name__ == "__main__":
    print(f"{len(GRIDS)} sprites OK")
    for sprite_name, sprite_rows in GRIDS.items():
        print(f"  {sprite_name:16} {len(sprite_rows[0]):3} x {len(sprite_rows)}")
