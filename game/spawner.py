class EnemySpawner:
    """Controla la aparicion progresiva de enemigos."""

    def __init__(self, factory, settings):
        self.factory = factory
        self.settings = settings
        self.frames_until_spawn = 0

    def reset(self):
        self.frames_until_spawn = 0

    def update(self, level, current_enemy_count):
        if current_enemy_count >= self.settings.max_enemies:
            return []

        self.frames_until_spawn -= 1
        if self.frames_until_spawn > 0:
            return []

        self.frames_until_spawn = self._spawn_interval(level)
        return [self.factory.create_enemy(level)]

    def _spawn_interval(self, level):
        interval = self.settings.enemy_spawn_frames - (level - 1) * self.settings.enemy_spawn_reduction_per_level
        return max(self.settings.enemy_min_spawn_frames, interval)
