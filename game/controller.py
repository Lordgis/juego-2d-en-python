import random

import pygame

from game import colors
from game.events import EventBus
from game.factories import EntityFactory
from game.input import InputHandler
from game.models import GameState, Particle
from game.movement import MovementSystem
from game.settings import SETTINGS
from game.spawner import EnemySpawner
from game.storage import ProgressStorage
from game.view import GameView


class GameController:
    """Game loop y coordinacion de sistemas del shooter."""

    def __init__(self):
        pygame.init()
        self.settings = SETTINGS
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption(self.settings.title)
        self.clock = pygame.time.Clock()
        self.running = True

        self.factory = EntityFactory(self.settings)
        self.input_handler = InputHandler()
        self.movement = MovementSystem(self.settings)
        self.spawner = EnemySpawner(self.factory, self.settings)
        self.storage = ProgressStorage(self.settings.progress_file)
        self.events = EventBus()
        self.events.subscribe("enemy_destroyed", self._create_hit_particles)

        self.state = GameState(high_score=self.storage.load_high_score())
        self.player = self.factory.create_player()
        self.bullets = []
        self.enemies = []
        self.particles = []
        self.shoot_cooldown = 0
        self.view = GameView(self.screen, self.settings)

    def run(self):
        while self.running:
            self.clock.tick(self.settings.fps)
            command = self.input_handler.read()
            self._update(command)
            self.view.render(self.state, self.player, self.bullets, self.enemies, self.particles)

        self.storage.save_high_score(self.state.high_score)
        pygame.quit()

    def _update(self, command):
        if command.quit_game:
            self.running = False

        if command.restart and not self.state.active:
            self._reset_game()

        if self.state.active:
            self._update_shooting(command)
            self.movement.move_player(self.player, command.horizontal, command.vertical)
            self._spawn_enemies()
            self._update_bullets()
            self._update_enemies()
            self._check_collisions()

        self._update_particles()

    def _update_shooting(self, command):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        if command.shoot and self.shoot_cooldown == 0:
            self.bullets.append(self.factory.create_bullet(self.player))
            self.shoot_cooldown = self.settings.shoot_cooldown_frames

    def _spawn_enemies(self):
        alive_enemies = len([enemy for enemy in self.enemies if enemy.alive])
        self.enemies.extend(self.spawner.update(self.state.level, alive_enemies))

    def _update_bullets(self):
        for bullet in self.bullets:
            self.movement.move_bullet(bullet)

        self.bullets = [bullet for bullet in self.bullets if self.movement.is_bullet_visible(bullet)]

    def _update_enemies(self):
        enemies_kept = []
        enemy_escaped = False

        for enemy in self.enemies:
            if enemy.alive:
                self.movement.move_enemy(enemy, self.player)
                if enemy.rect.right <= 0:
                    enemy_escaped = True
                    continue
            else:
                enemy.death_scale -= self.settings.enemy_death_scale_step
                enemy.death_angle += self.settings.enemy_rotation_speed
                if enemy.death_scale <= 0:
                    continue

            if self.movement.is_enemy_visible(enemy):
                enemies_kept.append(enemy)

        self.enemies = enemies_kept

        if enemy_escaped:
            self._lose_life()

    def _check_collisions(self):
        bullets_to_remove = []

        for bullet in self.bullets:
            for enemy in self.enemies:
                if enemy.alive and bullet.rect.colliderect(enemy.rect):
                    bullets_to_remove.append(bullet)
                    self._destroy_enemy(enemy)
                    break

        for bullet in bullets_to_remove:
            if bullet in self.bullets:
                self.bullets.remove(bullet)

        for enemy in self.enemies:
            if enemy.alive and enemy.rect.colliderect(self.player.rect):
                self._disable_enemy(enemy)
                self.events.publish("enemy_destroyed", enemy.rect.center)
                self._lose_life()
                break

    def _destroy_enemy(self, enemy):
        self._disable_enemy(enemy)
        self._add_score(self.settings.points_per_enemy)
        self.events.publish("enemy_destroyed", enemy.rect.center)

    def _disable_enemy(self, enemy):
        enemy.alive = False
        enemy.death_scale = 1.0
        enemy.death_angle = 0

    def _add_score(self, points):
        self.state.score += points
        self.state.enemies_destroyed += 1
        self.state.level = self.state.score // self.settings.points_per_level + 1

        if self.state.score > self.state.high_score:
            self.state.high_score = self.state.score

    def _lose_life(self):
        self.player.lives -= 1

        if self.player.lives <= 0:
            self.state.active = False

    def _reset_game(self):
        high_score = self.state.high_score
        self.state = GameState(high_score=high_score)
        self.player = self.factory.create_player()
        self.bullets.clear()
        self.enemies.clear()
        self.particles.clear()
        self.spawner.reset()
        self.shoot_cooldown = 0

    def _create_hit_particles(self, center):
        if center is None:
            return

        for _ in range(12):
            particle = Particle(
                x=center[0],
                y=center[1],
                velocity_x=random.uniform(-3, 3),
                velocity_y=random.uniform(-3, 3),
                life=random.randint(18, 35),
                color=random.choice([colors.YELLOW, colors.RED, colors.PURPLE]),
            )
            self.particles.append(particle)

        self.particles = self.particles[-self.settings.max_particles:]

    def _update_particles(self):
        for particle in self.particles:
            particle.x += particle.velocity_x
            particle.y += particle.velocity_y
            particle.life -= 1

        self.particles = [particle for particle in self.particles if particle.life > 0]
