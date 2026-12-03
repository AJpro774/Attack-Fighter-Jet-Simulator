# Attack Wing

A small side-scrolling fighter jet game in Python. You fly a training jet, shoot down rogue drones, and clear practice targets on the ground. The targets are machines, and hits show up as pixel explosions.

![Attack Wing gameplay](assets/preview.png)

## Install and run

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python main.py
```

Run those from this folder. If the `python` command is missing, use `py main.py` on Windows or `python3 main.py` on macOS and Linux. The same goes for `pip` / `py -m pip` / `python3 -m pip`.

## Controls

| Key | What it does |
| --- | --- |
| Arrow keys or W A S D | Fly. Up and down change altitude. Left slows you down, right speeds you up. |
| Space (hold) or J | Cannon |
| X, K, or Left Ctrl | Fire a missile. You only have a few. |
| M | Mute |
| P or Esc | Pause |
| Enter | Start the game, resume, or retry |
| R | Retry from the pause or game-over screen |
| Esc on the title screen | Quit |

Speed is something you can feel. Hold right and the ground scrolls faster, the engine flame gets longer, and the jet eases forward on the screen. The SPD number on the HUD is a made-up knots readout of that same throttle.

Drones and some ground targets shoot back slowly. Fly out of the way. Missiles steer a little toward a target in front of you, then fly straight if nobody is there. Pickups restore health or missile ammo. Your best score is saved in `highscore.txt` on this computer.

## How the picture stays sharp

The game draws into a 480×270 surface, then stretches it to the window with nearest-neighbor scaling. Each game pixel becomes a solid square instead of a blur. That stretch lives in `game/game.py` (`pygame.transform.scale`, not `smoothscale`).

The default scale is 3, which makes a 1440×810 window. If that is bigger than the screen, the game picks a smaller scale. Force one with `ATTACK_WING_SCALE` (for example `2`) or change `WINDOW_SCALE` in `game/settings.py`.

## Project layout

```
main.py                 start here
requirements.txt
assets/sprites/         PNG pictures the game loads
assets/preview.png      the screenshot above
game/
  settings.py           speeds, health, colors, layout
  sprite_art.py         the built-in pictures (shaded pixel art)
  assets.py             loads a PNG, or rebuilds it from sprite_art.py
  pixelfont.py          the 5×7 letters used on the HUD
  player.py             your jet
  enemies.py            drones, tanks, radars, and the spawner
  weapons.py            cannon shots and missiles
  effects.py            explosions, smoke, pickups
  background.py         sky, clouds, hills, ground (parallax)
  hud.py                health, speed, ammo, score
  screens.py            title, pause, game over
  world.py              one mission: move, shoot, collide
  game.py               window, states, and the frame loop
  audio.py              the beeps
  controls.py           one frame of keyboard input
  scoreboard.py         the saved best score
```

`game/settings.py` is the best first file to edit. It has no pygame in it, just numbers and colors.

## Editing the sprites

The built-in jets, clouds, and explosions are drawn in `game/sprite_art.py` and saved as PNG files in `assets/sprites/`. The player is a single-tail fighter in grey and blue, with a bubble canopy and a chin intake. Enemy drones are twin-tail jets in dark red and black, with a sensor turret instead of a cockpit. Both are built from separate parts (nose, wing, tail, intake, nozzle) so the silhouette stays a jet. Change a ramp such as `STEEL` or `RED` to recolor one, or move a part if you want a new shape.

Two ways to change a picture:

1. **Edit the drawing code, then export.**

   ```bash
   python main.py --export-sprites
   ```

   That rewrites the PNG files. `python -m game.sprite_art` lists every picture and its size without opening the game.

2. **Paint the PNG.** Open `assets/sprites/player.png` (and the others) in [Piskel](https://www.piskelapp.com/), LibreSprite, or Aseprite. Keep the background transparent. If a PNG exists, the game uses it and ignores the drawing code.

Exporting overwrites the PNGs. If you painted one by hand, don't export until you want the built-in art back.

The cannon and the flames attach using `ANCHORS` at the top of `game/sprite_art.py`. Those points are measured from the painted pixels. If you replace `player.png` with a different size, update `ANCHORS` so shots and flames still come from the right spot.

HUD colors are `COLORS` in `game/settings.py`. They update the next time you run the game. Sprite colors live in the ramps in `sprite_art.py` and show up after you export.

To see hitboxes while you play, set `ATTACK_WING_DEBUG` to `1` before launching.

## Check that the loop runs

```bash
python main.py --smoke
```

This flies a few hundred frames with a built-in autopilot and exits. It does not save a high score. Useful on a machine with no monitor if you set `SDL_VIDEODRIVER=dummy` first.

## Ideas for a next change

- Make the cannon slower or the jet faster in `game/settings.py`.
- Add a ground target: draw a sprite, then add a row to `GROUND_KINDS` in `game/enemies.py`. The spawner already picks from that table.
- Swap the beeps in `game/audio.py` for your own `.wav` files.
- Replace the endless spawner with a hand-built list of waves.
