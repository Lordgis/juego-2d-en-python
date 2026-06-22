import pygame

from game import colors
from game.models import Bullet, Enemy, GameState, Particle, Player
from game.settings import GameSettings


class GameView:
    """Capa de presentacion: dibuja el estado, pero no decide reglas."""

    def __init__(self, screen, settings: GameSettings):
        self.screen = screen
        self.settings = settings
        self.font = pygame.font.SysFont("Arial", 28)
        self.small_font = pygame.font.SysFont("Arial", 20)
        self.player_surface = self._create_player_surface()
        self.enemy_surface = self._create_enemy_surface()

    def render(self, state: GameState, player: Player, bullets: list[Bullet], enemies: list[Enemy], particles: list[Particle]):
        self.screen.fill(colors.BLACK)
        self._draw_sheared_panel(25, self.settings.screen_height - 45)
        self._draw_particles(particles)
        self._draw_player(player)
        self._draw_bullets(bullets)
        self._draw_enemies(enemies)
        self._draw_hud(state, player)

        if not state.active:
            self._draw_game_over()

        pygame.display.flip()

    def _create_player_surface(self):
        surface = pygame.Surface((self.settings.player_width, self.settings.player_height), pygame.SRCALPHA)
        pygame.draw.polygon(surface, colors.BLUE, [(5, 35), (45, 20), (5, 5)])
        pygame.draw.rect(surface, colors.WHITE, (10, 14, 18, 12))
        return surface

    def _create_enemy_surface(self):
        surface = pygame.Surface((self.settings.enemy_width, self.settings.enemy_height), pygame.SRCALPHA)
        pygame.draw.polygon(surface, colors.RED, [(8, 22), (52, 6), (52, 38)])
        pygame.draw.circle(surface, colors.YELLOW, (22, 22), 6)
        pygame.draw.rect(surface, colors.PURPLE, (42, 15, 10, 14))
        return surface

    def _draw_player(self, player: Player):
        if player.facing_right:
            surface = self.player_surface
        else:
            surface = pygame.transform.flip(self.player_surface, True, False)
        self.screen.blit(surface, player.rect)

    def _draw_bullets(self, bullets: list[Bullet]):
        for bullet in bullets:
            pygame.draw.rect(self.screen, colors.YELLOW, bullet.rect)

    def _draw_enemies(self, enemies: list[Enemy]):
        for enemy in enemies:
            self._draw_enemy(enemy)

    def _draw_enemy(self, enemy: Enemy):
        if enemy.alive:
            surface = self._enemy_surface_for_pattern(enemy)
            self.screen.blit(surface, enemy.rect)
            return

        width = max(1, int(self.settings.enemy_width * enemy.death_scale))
        height = max(1, int(self.settings.enemy_height * enemy.death_scale))
        scaled = pygame.transform.scale(self.enemy_surface, (width, height))
        rotated = pygame.transform.rotate(scaled, enemy.death_angle)
        draw_rect = rotated.get_rect(center=enemy.rect.center)
        self.screen.blit(rotated, draw_rect)

    def _enemy_surface_for_pattern(self, enemy: Enemy):
        if enemy.pattern == "zigzag" and enemy.direction_y < 0:
            return pygame.transform.flip(self.enemy_surface, False, True)
        if enemy.pattern == "tracking":
            surface = self.enemy_surface.copy()
            pygame.draw.circle(surface, colors.GREEN, (46, 22), 5)
            return surface
        return self.enemy_surface

    def _draw_particles(self, particles: list[Particle]):
        for particle in particles:
            pygame.draw.rect(self.screen, particle.color, (int(particle.x), int(particle.y), 5, 5))

    def _draw_hud(self, state: GameState, player: Player):
        lines = [
            "Vidas: " + str(player.lives),
            "Puntos: " + str(state.score),
            "Nivel: " + str(state.level),
            "Record: " + str(state.high_score),
            "Derribados: " + str(state.enemies_destroyed),
        ]

        for index, text in enumerate(lines):
            label = self.font.render(text, True, colors.WHITE)
            self.screen.blit(label, (20, 20 + index * 32))

        help_text = self.small_font.render("WASD/Flechas: mover | Espacio: disparar | R: reiniciar", True, colors.WHITE)
        self.screen.blit(help_text, (210, self.settings.screen_height - 38))

    def _draw_game_over(self):
        message = self.font.render("Fin del juego - Presiona R para reiniciar", True, colors.WHITE)
        rect = message.get_rect(center=(self.settings.screen_width // 2, self.settings.screen_height // 2))
        self.screen.blit(message, rect)

    def _draw_sheared_panel(self, x, y):
        width = 160
        height = 28
        shear = 25
        points = [
            (x + shear, y),
            (x + width + shear, y),
            (x + width, y + height),
            (x, y + height),
        ]
        pygame.draw.polygon(self.screen, colors.GREEN, points)
        pygame.draw.polygon(self.screen, colors.WHITE, points, 2)
