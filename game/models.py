from dataclasses import dataclass

import pygame


@dataclass
class Player:
    position: pygame.Vector2
    rect: pygame.Rect
    speed: int
    lives: int
    facing_right: bool = True


@dataclass
class Bullet:
    position: pygame.Vector2
    rect: pygame.Rect
    speed: int


@dataclass
class Enemy:
    position: pygame.Vector2
    rect: pygame.Rect
    speed: int
    pattern: str
    vertical_speed: int
    direction_y: int = 1
    age: int = 0
    alive: bool = True
    death_scale: float = 1.0
    death_angle: int = 0


@dataclass
class Particle:
    x: float
    y: float
    velocity_x: float
    velocity_y: float
    life: int
    color: tuple[int, int, int]


@dataclass
class GameState:
    score: int = 0
    level: int = 1
    high_score: int = 0
    active: bool = True
    enemies_destroyed: int = 0
