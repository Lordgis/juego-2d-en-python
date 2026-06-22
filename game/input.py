from dataclasses import dataclass

import pygame


@dataclass
class InputCommand:
    horizontal: int = 0
    vertical: int = 0
    shoot: bool = False
    restart: bool = False
    quit_game: bool = False


class InputHandler:
    """Traduce teclado y eventos de Pygame a comandos del juego."""

    def read(self) -> InputCommand:
        command = InputCommand()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                command.quit_game = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    command.shoot = True
                if event.key == pygame.K_r:
                    command.restart = True

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            command.horizontal -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            command.horizontal += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            command.vertical -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            command.vertical += 1

        return command
