from dataclasses import dataclass


@dataclass(frozen=True)
class GameSettings:
    """Configuracion central del juego.

    Tener estos valores en un solo lugar evita numeros "magicos" repartidos por
    el codigo y facilita ajustar dificultad, tamanos y colores.
    """

    screen_width: int = 1200
    screen_height: int = 800
    fps: int = 60
    title: str = "Shooter retro refactorizado"

    player_width: int = 55
    player_height: int = 40
    player_speed: int = 7
    player_lives: int = 3

    bullet_width: int = 16
    bullet_height: int = 8
    bullet_speed: int = 11
    shoot_cooldown_frames: int = 12

    enemy_width: int = 60
    enemy_height: int = 45
    enemy_base_speed: int = 3
    enemy_speed_per_level: int = 1
    enemy_vertical_speed: int = 3
    enemy_tracking_strength: float = 0.035
    enemy_death_scale_step: float = 0.035
    enemy_rotation_speed: int = 9
    enemy_spawn_frames: int = 75
    enemy_min_spawn_frames: int = 25
    enemy_spawn_reduction_per_level: int = 5
    max_enemies: int = 8

    points_per_enemy: int = 10
    points_per_level: int = 50
    max_particles: int = 40

    progress_file: str = "data/progress.json"


SETTINGS = GameSettings()
