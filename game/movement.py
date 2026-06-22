import pygame


class MovementSystem:
    """Centraliza movimiento, limites y patrones de entidades."""

    def __init__(self, settings):
        self.settings = settings
        self.screen_rect = pygame.Rect(0, 0, settings.screen_width, settings.screen_height)

    def move_player(self, player, horizontal, vertical):
        direction = pygame.Vector2(horizontal, vertical)
        if direction.length_squared() > 0:
            direction = direction.normalize()
            if direction.x != 0:
                player.facing_right = direction.x > 0

        player.position += direction * player.speed
        self._sync_rect(player)
        player.rect.clamp_ip(self.screen_rect)
        player.position.update(player.rect.topleft)

    def move_bullet(self, bullet):
        bullet.position.x += bullet.speed
        self._sync_rect(bullet)

    def move_enemy(self, enemy, player):
        enemy.age += 1
        enemy.position.x -= enemy.speed

        if enemy.pattern == "zigzag":
            enemy.position.y += enemy.direction_y * enemy.vertical_speed
            if enemy.position.y <= 45 or enemy.position.y + enemy.rect.height >= self.settings.screen_height - 45:
                enemy.direction_y *= -1

        if enemy.pattern == "tracking":
            target_y = player.rect.centery - enemy.rect.height / 2
            enemy.position.y += (target_y - enemy.position.y) * self.settings.enemy_tracking_strength

        self._sync_rect(enemy)

    def is_bullet_visible(self, bullet):
        return bullet.rect.left < self.settings.screen_width

    def is_enemy_visible(self, enemy):
        return enemy.rect.right > 0 or not enemy.alive

    def _sync_rect(self, entity):
        entity.rect.topleft = (round(entity.position.x), round(entity.position.y))
