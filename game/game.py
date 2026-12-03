"""Window, game states, and the frame loop.

States
------
title     -> press Enter
playing   -> fly until your health runs out
paused    -> Enter resumes, R retries, Esc returns to the title
game over -> Enter retries, Esc returns to the title

Drawing happens on a 480x270 surface. The last step of draw() stretches
that surface to the window with nearest-neighbor scaling, which keeps
every pixel a sharp square.
"""

from __future__ import annotations

import sys

import pygame

from game import screens
from game.assets import Assets
from game.audio import Audio
from game.background import Background
from game.controls import Controls
from game.hud import draw as draw_hud
from game.scoreboard import load_high_score, save_high_score
from game.settings import (
    FPS,
    GAME_TITLE,
    HIGHSCORE_PATH,
    HINT_FRAMES,
    INTERNAL_H,
    INTERNAL_W,
    WINDOW_SCALE,
)
from game.world import World

TITLE = "title"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "gameover"


def configure_windows_dpi() -> None:
    """Ask Windows not to blur the window.

    Without this, Windows may stretch the game a second time and soften
    the pixels. Other systems don't need it.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def choose_scale() -> int:
    """Pick how many screen pixels each game pixel becomes.

    ATTACK_WING_SCALE=3 forces a size. Otherwise we use the largest scale
    that fits, so a small laptop doesn't open a window bigger than the display.
    """
    import os

    raw = os.environ.get("ATTACK_WING_SCALE")
    if raw:
        try:
            return max(1, min(6, int(raw)))
        except ValueError:
            print("ATTACK_WING_SCALE should be a whole number. Using 4.")
    info = pygame.display.Info()
    if info.current_w < INTERNAL_W or info.current_h < INTERNAL_H:
        return WINDOW_SCALE
    scale = min(info.current_w // INTERNAL_W, info.current_h // INTERNAL_H, 5)
    if info.current_h < INTERNAL_H * scale + 80 and scale > 1:
        scale -= 1
    return max(1, scale)


class Game:
    def __init__(self) -> None:
        configure_windows_dpi()
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        self.scale = choose_scale()
        size = (INTERNAL_W * self.scale, INTERNAL_H * self.scale)
        try:
            self.screen = pygame.display.set_mode(size)
        except pygame.error as exc:
            print(f"Could not open a window ({exc}).")
            raise SystemExit(1) from exc
        self.internal = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self.assets = Assets()
        self.audio = Audio()
        self.best = load_high_score(HIGHSCORE_PATH)
        self.save_scores = True
        self.title_bg = Background(self.assets)
        self.title_scroll = 0.0
        self.time = 0.0
        self.state = TITLE
        self.world: World | None = None
        self.gameover_age = 0.0
        self.new_best = False
        self.clock = pygame.time.Clock()
        self.running = True
        pygame.display.set_caption(GAME_TITLE)
        self._set_icon()

    def _set_icon(self) -> None:
        image = self.assets.get("player")
        icon = pygame.transform.scale(image, (image.get_width() * 2, image.get_height() * 2))
        try:
            pygame.display.set_icon(icon)
        except pygame.error:
            pass

    def run(self) -> None:
        try:
            while self.running:
                dt = min(self.clock.tick(FPS) / (1000 / FPS), 3.0)
                events = pygame.event.get()
                self._handle_window(events)
                if not self.running:
                    break
                self.step(self._controls(events), dt)
                self.draw()
                pygame.display.flip()
        finally:
            pygame.quit()

    def run_smoke(self, frames: int = 360, screenshot: str | None = None, title_shot: str | None = None) -> int:
        """Fly by itself for a few hundred frames and make sure nothing crashes.

        This is how we check the game on a machine with no monitor.
        Set SDL_VIDEODRIVER=dummy before launching Python.
        """
        self.save_scores = False
        problems: list[str] = []
        try:
            if title_shot:
                self.time = 12
                self.title_scroll = 48
                self.draw()
                self._save(title_shot, self._scaled())
            self.start_game(seed=7)
            best_image: pygame.Surface | None = None
            best_interest = -1
            latest_playing: pygame.Surface | None = None
            for frame in range(frames):
                self.step(self._autopilot(frame), 1.0)
                self.draw()
                picture = self._scaled()
                # Prefer a later frame so the control hint has faded
                # and the picture shows the fight, not the tutorial line.
                if self.state == PLAYING:
                    latest_playing = picture
                    interest = self._interest()
                    if frame >= 100 and interest >= best_interest:
                        best_interest = interest
                        best_image = picture
                pygame.event.pump()
            if best_image is None:
                best_image = latest_playing
            if screenshot:
                if best_image is None:
                    problems.append("no gameplay frame to save")
                else:
                    self._save(screenshot, best_image)
            kills = self.world.kills if self.world else 0
            score = self.world.score if self.world else 0
            shots = self.world.shots_fired if self.world else 0
            spawned = self.world.spawned if self.world else 0
            problems.extend(self._exercise_menus())
            if shots <= 0:
                problems.append("the cannon never fired")
            if spawned < 4:
                problems.append("enemies did not spawn")
            if kills < 1:
                problems.append("nothing was destroyed")
            if self.internal.get_size() != (INTERNAL_W, INTERNAL_H):
                problems.append("internal resolution changed")
            if problems:
                print("Smoke test failed: " + "; ".join(problems))
                return 1
            print(
                f"Smoke test passed ({frames} frames, score={score}, "
                f"kills={kills}, shots={shots}, window={self.screen.get_size()[0]}x{self.screen.get_size()[1]})."
            )
            return 0
        finally:
            pygame.quit()

    def step(self, controls: Controls, dt: float) -> None:
        self.time += dt
        if self.state == TITLE:
            self.title_scroll += 0.45 * dt
            if controls.confirm:
                self.start_game()
            elif controls.back:
                self.running = False
            return

        if self.state == PAUSED:
            if controls.restart:
                self.start_game()
            elif controls.back:
                self.state = TITLE
            elif controls.confirm or controls.pause:
                self.state = PLAYING
            return

        if self.state == GAME_OVER:
            self.gameover_age += dt
            if self.gameover_age < 20:
                return
            if controls.confirm or controls.restart:
                self.start_game()
            elif controls.back:
                self.state = TITLE
            return

        # PLAYING
        if controls.pause or controls.back:
            self.state = PAUSED
            return
        assert self.world is not None
        result = self.world.update(controls, dt)
        if result == "gameover":
            self._finish_run()

    def start_game(self, seed: int | None = None) -> None:
        self.world = World(self.assets, self.audio, seed=seed)
        self.state = PLAYING
        self.gameover_age = 0.0
        self.new_best = False

    def draw(self) -> None:
        if self.state == TITLE:
            self.internal.fill((0, 0, 0))
            self.title_bg.draw(self.internal, self.title_scroll)
            screens.draw_title(self.internal, self.assets, self.time, self.best)
        else:
            assert self.world is not None
            self.world.draw(self.internal)
            draw_hud(self.internal, self.world.player, self.world.score, self.audio.muted)
            if self.state == PLAYING and self.world.age < HINT_FRAMES:
                screens.draw_hint(self.internal)
            if self.state == PAUSED:
                screens.draw_pause(self.internal)
            elif self.state == GAME_OVER:
                screens.draw_game_over(self.internal, self.world.score, self.best, self.new_best)
        # Nearest-neighbor scale: each game pixel becomes a solid square.
        # smoothscale would blur it, which breaks the pixel-art look.
        scaled = pygame.transform.scale(self.internal, self.screen.get_size())
        self.screen.blit(scaled, (0, 0))

    def _finish_run(self) -> None:
        assert self.world is not None
        score = self.world.score
        self.new_best = score > self.best
        if self.new_best:
            self.best = score
            if self.save_scores:
                save_high_score(HIGHSCORE_PATH, score)
        self.state = GAME_OVER
        self.gameover_age = 0.0
        self.audio.play("gameover")

    def _controls(self, events: list[pygame.event.Event]) -> Controls:
        keys = pygame.key.get_pressed()
        controls = Controls(
            up=bool(keys[pygame.K_UP] or keys[pygame.K_w]),
            down=bool(keys[pygame.K_DOWN] or keys[pygame.K_s]),
            left=bool(keys[pygame.K_LEFT] or keys[pygame.K_a]),
            right=bool(keys[pygame.K_RIGHT] or keys[pygame.K_d]),
            fire=bool(keys[pygame.K_SPACE] or keys[pygame.K_j]),
        )
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                controls.confirm = True
            if event.key == pygame.K_SPACE and self.state != PLAYING:
                controls.confirm = True
            if event.key in (pygame.K_x, pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_k) and self.state == PLAYING:
                controls.missile = True
            if event.key == pygame.K_p:
                controls.pause = True
            if event.key == pygame.K_ESCAPE:
                controls.back = True
            if event.key == pygame.K_r:
                controls.restart = True
            if event.key == pygame.K_m:
                self.audio.toggle()
        return controls

    def _handle_window(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWMINIMIZED) and self.state == PLAYING:
                # Alt-tab shouldn't fly the jet into a hill while you are away.
                self.state = PAUSED

    def _autopilot(self, frame: int) -> Controls:
        """A simple pilot used only by --smoke, so the demo actually shoots."""
        assert self.world is not None
        player = self.world.player
        controls = Controls(fire=not player.exploding, right=frame < 30)
        target = self.world.lead_target()
        if target is None:
            controls.up = (frame // 20) % 2 == 0
            controls.down = not controls.up
            return controls
        target_y = target.y + target.h / 2
        player_y = player.y + player.height / 2
        if player_y > target_y + 1:
            controls.up = True
        elif player_y < target_y - 1:
            controls.down = True
        if frame % 48 == 20 and abs(player_y - target_y) < 20:
            controls.missile = True
        return controls

    def _interest(self) -> int:
        if self.world is None:
            return 0
        from game.enemies import EnemyJet

        visible = 0
        for enemy in self.world.enemies:
            sx = enemy.screen_x(self.world.camera)
            if -8 < sx < INTERNAL_W:
                # Prefer a frame that actually shows a drone, not only a tank.
                visible += 3 if isinstance(enemy, EnemyJet) else 1
        # An empty sky is a dull screenshot, even if a spark is still on screen.
        if visible <= 0:
            return 0
        return (
            visible * 4
            + len(self.world.player_bullets)
            + len(self.world.missiles) * 3
            + len(self.world.explosions) * 5
        )

    def _exercise_menus(self) -> list[str]:
        """Walk title, pause, death, and retry once so those screens can't crash."""
        problems: list[str] = []
        if self.state != PLAYING:
            self.start_game(seed=3)
        assert self.world is not None
        self.world.kill_player()
        for _ in range(80):
            self.step(Controls(), 1.0)
            self.draw()
        if self.state != GAME_OVER:
            problems.append("player death did not reach game over")
            return problems
        self.step(Controls(confirm=True), 1.0)
        if self.state != PLAYING:
            problems.append("retry from game over failed")
            return problems
        self.step(Controls(pause=True), 1.0)
        self.draw()
        if self.state != PAUSED:
            problems.append("pause failed")
            return problems
        self.step(Controls(back=True), 1.0)
        self.draw()
        if self.state != TITLE:
            problems.append("escape from pause did not return to the title")
            return problems
        self.step(Controls(confirm=True), 1.0)
        if self.state != PLAYING:
            problems.append("start from the title failed")
        return problems

    def _scaled(self) -> pygame.Surface:
        return pygame.transform.scale(self.internal, self.screen.get_size()).copy()

    @staticmethod
    def _save(path: str, image: pygame.Surface) -> None:
        from pathlib import Path

        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(image, str(destination))
