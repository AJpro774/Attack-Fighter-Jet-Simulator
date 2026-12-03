"""One flying mission: the player, everyone shooting at them, and the score.

world.update() is the gameplay. It does not know about the title screen.
game.py calls it while you are flying, then draws the result.
"""

from __future__ import annotations

import math
import random

import pygame

from game.assets import Assets
from game.audio import Audio
from game.background import Background
from game.controls import Controls
from game.effects import Debris, Explosion, FloatText, Pickup, Puff, Smoke, Spark
from game.enemies import GROUND_KINDS, EnemyJet, GroundTarget, Spawner
from game.player import Player
from game.settings import (
    BULLET_SPEED,
    COLORS,
    DEATH_FRAMES,
    DEBUG,
    GRACE_FRAMES,
    GROUND_Y,
    GUN_DAMAGE,
    HEALTH_PICKUP,
    INTERNAL_H,
    INTERNAL_W,
    MAX_ENEMY_BULLETS,
    MAX_HEALTH,
    MAX_MISSILES,
    MISSILE_DAMAGE,
    MISSILE_PICKUP,
    RAM_DAMAGE,
    TOP_Y,
)
from game.weapons import Bullet, Missile


class World:
    def __init__(self, assets: Assets, audio: Audio, seed: int | None = None) -> None:
        self.assets = assets
        self.audio = audio
        self.rng = random.Random(seed if seed is not None else random.randrange(1, 1_000_000))
        self.background = Background(assets)
        self.canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
        body = assets.get("player")
        self.player = Player(body.get_width(), body.get_height())
        self.camera = 0.0
        self.age = 0.0
        self.score = 0
        self.kills = 0
        self.spawned = 0
        self.shots_fired = 0
        self.shake = 0.0
        self.death_timer = 0.0
        self.puff_cd = 0.0
        self.enemies: list[EnemyJet | GroundTarget] = []
        self.player_bullets: list[Bullet] = []
        self.enemy_bullets: list[Bullet] = []
        self.missiles: list[Missile] = []
        self.explosions: list[Explosion] = []
        self.sparks: list[Spark] = []
        self.puffs: list[Puff] = []
        self.smoke: list[Smoke] = []
        self.debris: list[Debris] = []
        self.floaters: list[FloatText] = []
        self.pickups: list[Pickup] = []
        self.spawner = Spawner()
        self.spawner.opening(self)

    def update(self, controls: Controls, dt: float) -> str | None:
        if self.player.exploding:
            self._update_dying(dt)
            if self.death_timer <= 0:
                return "gameover"
            return None
        self._update_play(controls, dt)
        return None

    def kill_player(self) -> None:
        self.player.health = 0
        self._begin_death()

    def lead_target(self) -> EnemyJet | GroundTarget | None:
        """The nearest foe still ahead of the jet. The smoke test aims at it."""
        best: EnemyJet | GroundTarget | None = None
        best_x = 1e9
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            sx = enemy.screen_x(self.camera)
            if sx < self.player.x - 4:
                continue
            if sx < best_x:
                best_x = sx
                best = enemy
        return best

    def spawn_jet(self, world_x: float | None = None, y: float | None = None) -> None:
        image = self.assets.get("enemy_jet")
        if world_x is None:
            world_x = self.camera + INTERNAL_W + self.rng.randint(16, 90)
        if y is None:
            y = self.rng.randint(TOP_Y + 4, GROUND_Y - image.get_height() - 36)
        vx = -self.rng.uniform(0.25, 0.55)
        self.enemies.append(EnemyJet(world_x, y, vx, image, self.rng))
        self.spawned += 1

    def spawn_ground(self, world_x: float | None = None, kind: str | None = None) -> None:
        if kind is None:
            kind = self.rng.choice(tuple(GROUND_KINDS))
        image = self.assets.get(str(GROUND_KINDS[kind]["sprite"]))
        if world_x is None:
            world_x = self.camera + INTERNAL_W + self.rng.randint(8, 110)
        y = GROUND_Y - image.get_height() + 1
        self.enemies.append(GroundTarget(world_x, y, kind, image, self.rng))
        self.spawned += 1

    def draw(self, target: pygame.Surface) -> None:
        self.background.draw(self.canvas, self.camera)
        self._draw_scenery()
        for puff in self.puffs:
            puff.draw(self.canvas, self.camera)
        for puff in self.smoke:
            puff.draw(self.canvas, self.camera)
        for enemy in self.enemies:
            if isinstance(enemy, GroundTarget):
                enemy.draw(self.canvas, self.camera, self.assets)
        for pickup in self.pickups:
            pickup.draw(self.canvas, self.camera, self.assets)
        for enemy in self.enemies:
            if isinstance(enemy, EnemyJet):
                enemy.draw(self.canvas, self.camera, self.assets)
        self.player.draw(self.canvas, self.assets)
        for bullet in self.player_bullets:
            bullet.draw(self.canvas, self.assets)
        for bullet in self.enemy_bullets:
            bullet.draw(self.canvas, self.assets)
        for missile in self.missiles:
            missile.draw(self.canvas, self.assets)
        for explosion in self.explosions:
            explosion.draw(self.canvas, self.camera)
        for spark in self.sparks:
            spark.draw(self.canvas, self.camera)
        for chunk in self.debris:
            chunk.draw(self.canvas, self.camera)
        for floater in self.floaters:
            floater.draw(self.canvas, self.camera)
        if DEBUG:
            self._draw_debug()

        ox, oy = self._shake_offset()
        target.fill(COLORS["sky_top"])
        target.blit(self.canvas, (ox, oy))

    def _update_play(self, controls: Controls, dt: float) -> None:
        self.player.update(controls.up, controls.down, controls.left, controls.right, dt)
        self.camera += self.player.speed * dt
        self.age += dt
        self.shake = max(0.0, self.shake - dt)
        self._emit_puff(dt)
        self.spawner.update(self)

        can_shoot = self.age >= GRACE_FRAMES
        player_x, player_y = self.player.center()
        bullet_image = self.assets.get("bullet_enemy")
        for enemy in self.enemies:
            shot = enemy.update(dt, self.camera, player_x, player_y, can_shoot, self.rng, bullet_image)
            if shot is not None and len(self.enemy_bullets) < MAX_ENEMY_BULLETS:
                self.enemy_bullets.append(shot)

        self._fire_weapons(controls)
        for bullet in self.player_bullets:
            bullet.update(dt)
        for bullet in self.enemy_bullets:
            bullet.update(dt)
        for missile in self.missiles:
            missile.update(dt)
            if missile.alive and int(self.age) % 2 == 0:
                self.smoke.append(Smoke(self.camera + missile.x, missile.y + missile.h / 2))
        self._collide()
        for missile in self.missiles:
            if missile.alive and missile.hit_ground:
                missile.alive = False
                self._boom(self.camera + missile.x + missile.w / 2, GROUND_Y - 2, scale=1, frame_time=4)
        for pickup in self.pickups:
            pickup.update(dt, self.age)
        self._update_fx(dt)
        self._cleanup()

    def _update_dying(self, dt: float) -> None:
        # Keep the world moving so the explosion stays attached to the sky
        # instead of freezing into a screenshot.
        self.death_timer -= dt
        self.age += dt
        self.camera += self.player.speed * dt
        self.shake = max(0.0, self.shake - dt)
        player_x, player_y = self.player.center()
        bullet_image = self.assets.get("bullet_enemy")
        for enemy in self.enemies:
            enemy.update(dt, self.camera, player_x, player_y, False, self.rng, bullet_image)
        for bullet in self.player_bullets:
            bullet.update(dt)
        for bullet in self.enemy_bullets:
            bullet.update(dt)
        for missile in self.missiles:
            missile.update(dt)
        for pickup in self.pickups:
            pickup.update(dt, self.age)
        self._update_fx(dt)
        self._cleanup()

    def _fire_weapons(self, controls: Controls) -> None:
        if self.player.wants_shot(controls.fire):
            image = self.assets.get("bullet_player")
            nose_x, nose_y = self.player.nose()
            self.player_bullets.append(
                Bullet(
                    nose_x,
                    nose_y - image.get_height() / 2,
                    BULLET_SPEED,
                    0,
                    "bullet_player",
                    GUN_DAMAGE,
                    image,
                )
            )
            self.shots_fired += 1
            self.audio.play("shoot")

        launched = self.player.wants_missile(controls.missile)
        if launched == "empty":
            self.audio.play("dry")
        elif launched == "fire":
            image = self.assets.get("missile")
            nose_x, nose_y = self.player.nose()
            self.missiles.append(
                Missile(
                    nose_x - 10,
                    nose_y - image.get_height() / 2,
                    image,
                    self._acquire_target(),
                )
            )
            self.audio.play("missile")

    def _acquire_target(self) -> EnemyJet | GroundTarget | None:
        best: EnemyJet | GroundTarget | None = None
        best_score: float | None = None
        px = self.player.x + self.player.width * 0.5
        py = self.player.y + self.player.height * 0.5
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            sx = enemy.screen_x(self.camera)
            if sx < px:
                continue
            sy = enemy.y + enemy.h / 2
            dy = abs(sy - py)
            if dy > 130:
                continue
            score = (sx - px) + dy * 1.4
            if best_score is None or score < best_score:
                best_score = score
                best = enemy
        return best

    def _collide(self) -> None:
        for bullet in self.player_bullets:
            if not bullet.alive:
                continue
            rect = bullet.rect()
            for enemy in self.enemies:
                if enemy.alive and rect.colliderect(enemy.screen_rect(self.camera)):
                    bullet.alive = False
                    self._sparks(self.camera + bullet.x, bullet.y, COLORS["yellow"], 4)
                    if enemy.hurt(bullet.damage):
                        self._destroy_enemy(enemy)
                    else:
                        self.audio.play("hit")
                    break

        for missile in self.missiles:
            if not missile.alive:
                continue
            rect = missile.rect()
            for enemy in self.enemies:
                if enemy.alive and rect.colliderect(enemy.screen_rect(self.camera)):
                    missile.alive = False
                    if enemy.hurt(MISSILE_DAMAGE):
                        self._destroy_enemy(enemy)
                    else:
                        self._sparks(enemy.world_x + enemy.w / 2, enemy.y, COLORS["yellow"], 5)
                        self.audio.play("hit")
                    break

        if self.player.exploding:
            return

        for bullet in self.enemy_bullets:
            if bullet.alive and bullet.rect().colliderect(self.player.hitbox()):
                bullet.alive = False
                self._player_hit(1)

        if self.player.exploding:
            return

        hitbox = self.player.hitbox()
        for enemy in self.enemies:
            if enemy.alive and hitbox.colliderect(enemy.screen_rect(self.camera)):
                self._destroy_enemy(enemy)
                self._player_hit(RAM_DAMAGE)
                self.shake = max(self.shake, 6)
                if self.player.exploding:
                    return

        for pickup in self.pickups:
            if pickup.alive and hitbox.colliderect(pickup.rect(self.camera)):
                self._collect(pickup)

    def _player_hit(self, amount: int) -> None:
        if self.player.invuln > 0 or self.player.exploding:
            return
        died = self.player.hurt(amount)
        self._sparks(
            self.camera + self.player.x + self.player.width / 2,
            self.player.y + self.player.height / 2,
            COLORS["orange"],
            6,
        )
        self.shake = max(self.shake, 4)
        if died:
            self._begin_death()
        else:
            self.audio.play("hit")

    def _begin_death(self) -> None:
        if self.player.exploding:
            return
        self.player.exploding = True
        self.player.health = 0
        self.death_timer = DEATH_FRAMES
        px = self.camera + self.player.x + self.player.width / 2
        py = self.player.y + self.player.height / 2
        self.explosions.append(Explosion(px, py, self.assets, scale=2, frame_time=7))
        self._sparks(px, py, COLORS["yellow"], 12)
        self.shake = 8
        self.audio.play("explosion")

    def _destroy_enemy(self, enemy: EnemyJet | GroundTarget) -> None:
        # Two shots can connect on the same frame. Only pay out once.
        if enemy.rewarded:
            return
        enemy.rewarded = True
        enemy.alive = False
        self.score = min(999999, self.score + enemy.points)
        self.kills += 1
        center_x = enemy.world_x + enemy.w / 2
        center_y = enemy.y + enemy.h / 2
        self._boom(center_x, center_y, scale=1, frame_time=6)
        self.floaters.append(FloatText(enemy.world_x, enemy.y - 6, f"+{enemy.points}", COLORS["yellow"]))
        self.audio.play("explosion")
        self.shake = max(self.shake, 3)
        self._maybe_drop(enemy, center_x, center_y)

    def _maybe_drop(self, enemy: EnemyJet | GroundTarget, world_x: float, y: float) -> None:
        # You can't turn around, so a pickup you can't use becomes points
        # instead of sailing off behind you.
        if self.player.missiles < MAX_MISSILES and self.rng.random() < 0.30:
            image = self.assets.get("pickup_missile")
            self.pickups.append(Pickup(world_x, y - image.get_height() / 2, "missile", image))
        elif self.player.health < MAX_HEALTH and self.rng.random() < 0.24:
            image = self.assets.get("pickup_health")
            self.pickups.append(Pickup(world_x, y - image.get_height() / 2, "health", image))

    def _collect(self, pickup: Pickup) -> None:
        pickup.life = 0
        if pickup.kind == "health" and self.player.health < MAX_HEALTH:
            self.player.heal(HEALTH_PICKUP)
            self.floaters.append(FloatText(pickup.world_x, pickup.y - 8, "+HP", COLORS["green"]))
        elif pickup.kind == "missile" and self.player.missiles < MAX_MISSILES:
            self.player.add_missiles(MISSILE_PICKUP)
            self.floaters.append(FloatText(pickup.world_x, pickup.y - 8, "+MSL", COLORS["orange"]))
        else:
            self.score = min(999999, self.score + 50)
            self.floaters.append(FloatText(pickup.world_x, pickup.y - 8, "+50", COLORS["yellow"]))
        self.audio.play("pickup")

    def _boom(self, world_x: float, y: float, scale: int, frame_time: float) -> None:
        self.explosions.append(Explosion(world_x, y, self.assets, scale=scale, frame_time=frame_time))
        self._sparks(world_x, y, COLORS["orange"], 8)
        self._debris(world_x, y)

    def _sparks(self, world_x: float, y: float, color: tuple[int, int, int], count: int) -> None:
        if len(self.sparks) > 80:
            return
        for _ in range(count):
            angle = self.rng.random() * math.tau
            speed = self.rng.uniform(0.6, 2.0)
            self.sparks.append(
                Spark(
                    world_x,
                    y,
                    math.cos(angle) * speed * 1.4,
                    math.sin(angle) * speed * 1.4,
                    color,
                    self.rng.uniform(8, 16),
                )
            )

    def _debris(self, world_x: float, y: float) -> None:
        if len(self.debris) > 40:
            return
        colors = (COLORS["steel"], COLORS["orange"], COLORS["highlight"], COLORS["sand"])
        for _ in range(4):
            self.debris.append(
                Debris(
                    world_x,
                    y,
                    self.rng.uniform(-1.6, 1.6),
                    self.rng.uniform(-2.2, 0.4),
                    colors[self.rng.randrange(len(colors))],
                )
            )

    def _emit_puff(self, dt: float) -> None:
        self.puff_cd -= dt
        if self.puff_cd > 0:
            return
        self.puff_cd = 2
        ex, ey = self.player.engine()
        self.puffs.append(Puff(self.camera + ex, ey + self.rng.uniform(-1, 1)))

    def _update_fx(self, dt: float) -> None:
        for explosion in self.explosions:
            explosion.update(dt)
        for spark in self.sparks:
            spark.update(dt)
        for puff in self.puffs:
            puff.update(dt)
        for puff in self.smoke:
            puff.update(dt)
        for chunk in self.debris:
            chunk.update(dt)
        for floater in self.floaters:
            floater.update(dt)

    def _cleanup(self) -> None:
        self.enemies = [
            enemy for enemy in self.enemies if enemy.alive and enemy.screen_x(self.camera) > -80
        ]
        self.player_bullets = [bullet for bullet in self.player_bullets if bullet.alive]
        self.enemy_bullets = [bullet for bullet in self.enemy_bullets if bullet.alive]
        self.missiles = [missile for missile in self.missiles if missile.alive]
        self.explosions = [explosion for explosion in self.explosions if explosion.alive]
        self.sparks = [spark for spark in self.sparks if spark.life > 0]
        self.puffs = [puff for puff in self.puffs if puff.life > 0]
        self.smoke = [puff for puff in self.smoke if puff.life > 0]
        self.debris = [chunk for chunk in self.debris if chunk.life > 0]
        self.floaters = [floater for floater in self.floaters if floater.life > 0]
        self.pickups = [
            pickup for pickup in self.pickups if pickup.alive and pickup.world_x - self.camera > -30
        ]

    def _draw_scenery(self) -> None:
        # The same chunk index always grows the same tree, so the ground
        # doesn't reshuffle while you look at it.
        chunk = 220
        first = int((self.camera - 30) // chunk)
        last = int((self.camera + INTERNAL_W + 30) // chunk)
        for index in range(max(0, first), last + 1):
            rng = random.Random(5000 + index * 17)
            kind = rng.choice(("tree", "tree", "bush", "rock", "none", "none"))
            if kind == "none":
                continue
            image = self.assets.get(kind)
            world_x = index * chunk + rng.randint(0, max(1, chunk - image.get_width()))
            screen_x = int(world_x - self.camera)
            screen_y = GROUND_Y - image.get_height() + 1
            self.canvas.blit(image, (screen_x, screen_y))

    def _draw_debug(self) -> None:
        pygame.draw.rect(self.canvas, COLORS["green"], self.player.hitbox(), 1)
        for enemy in self.enemies:
            pygame.draw.rect(self.canvas, COLORS["red"], enemy.screen_rect(self.camera), 1)
        for bullet in self.player_bullets + self.enemy_bullets:
            pygame.draw.rect(self.canvas, COLORS["yellow"], bullet.rect(), 1)

    def _shake_offset(self) -> tuple[int, int]:
        if self.shake <= 0:
            return 0, 0
        mag = 3 if self.shake >= 3 else 2
        jitter = int(self.shake * 3)
        ox = mag if jitter % 2 == 0 else -mag
        oy = mag if jitter % 3 == 0 else -mag
        return ox, oy
