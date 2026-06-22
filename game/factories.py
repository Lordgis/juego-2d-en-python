import random

import pygame

from game.models import Bullet, Enemy, Player
from game.settings import GameSettings


class EntityFactory:
    """Factory simple para crear entidades del juego.

    Si en el futuro existen varios tipos de enemigos, balas o jugadores, este
    sera el lugar natural para centralizar esa creacion.
    """

    def __init__(self, settings: GameSettings):
        self.settings = settings

    def create_player(self) -> Player:
        x = 55
        y = (self.settings.screen_height - self.settings.player_height) // 2
        rect = pygame.Rect(x, y, self.settings.player_width, self.settings.player_height)
        position = pygame.Vector2(rect.topleft)
        return Player(position=position, rect=rect, speed=self.settings.player_speed, lives=self.settings.player_lives)

    def create_bullet(self, player: Player) -> Bullet:
        x = player.rect.right
        y = player.rect.centery - self.settings.bullet_height // 2
        rect = pygame.Rect(x, y, self.settings.bullet_width, self.settings.bullet_height)
        position = pygame.Vector2(rect.topleft)
        return Bullet(position=position, rect=rect, speed=self.settings.bullet_speed)

    def create_enemy(self, level: int, pattern: str | None = None) -> Enemy:
        x = self.settings.screen_width
        y = random.randint(70, self.settings.screen_height - self.settings.enemy_height - 70)
        speed = self.settings.enemy_base_speed + (level - 1) * self.settings.enemy_speed_per_level
        selected_pattern = pattern or random.choice(["linear", "zigzag", "tracking"])
        rect = pygame.Rect(x, y, self.settings.enemy_width, self.settings.enemy_height)
        position = pygame.Vector2(rect.topleft)
        return Enemy(
            position=position,
            rect=rect,
            speed=speed,
            pattern=selected_pattern,
            vertical_speed=self.settings.enemy_vertical_speed,
            direction_y=random.choice([-1, 1]),
        )
