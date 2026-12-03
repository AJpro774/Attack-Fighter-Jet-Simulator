"""Start Attack Wing.

From this folder:

    pip install -r requirements.txt
    python main.py

You can also run it from somewhere else. Python puts the folder that
contains this file on the import path, so `python path/to/main.py` works.
"""

from __future__ import annotations

import argparse
import os
import sys


def configure_windows_dpi() -> None:
    # Imported lazily so `python main.py --help` works even before pygame
    # is installed. Game.__init__ calls the real copy as well.
    from game.game import configure_windows_dpi as _configure

    _configure()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Attack Wing, a pixel-art fighter jet game.")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="fly a few hundred frames with a built-in autopilot, then exit",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=360,
        help="how many frames --smoke plays (default 360)",
    )
    parser.add_argument(
        "--screenshot",
        metavar="FILE",
        help="with --smoke, save a gameplay picture to this PNG",
    )
    parser.add_argument(
        "--title-shot",
        metavar="FILE",
        help="with --smoke, also save the title screen to this PNG",
    )
    parser.add_argument(
        "--export-sprites",
        action="store_true",
        help="rebuild assets/sprites/*.png from the pictures drawn in game/sprite_art.py",
    )
    args = parser.parse_args(argv)

    try:
        import pygame
    except ImportError:
        print("Pygame is not installed.")
        print("From this folder run:  pip install -r requirements.txt")
        return 1

    if args.export_sprites:
        # If there is no display, SDL's dummy driver can still save PNGs.
        # The variable is read when pygame starts, so set it first.
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    configure_windows_dpi()

    if args.export_sprites:
        pygame.init()
        try:
            pygame.display.set_mode((32, 32))
        except pygame.error as exc:
            print(f"Could not start pygame ({exc}).")
            return 1
        from game.assets import export_all

        export_all()
        pygame.quit()
        return 0

    from game.game import Game

    game = Game()
    if args.smoke:
        frames = max(1, args.frames)
        return game.run_smoke(frames=frames, screenshot=args.screenshot, title_shot=args.title_shot)
    game.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
