# Mejora estructural: shooter arcade

> Nota: este documento describe la evolucion a shooter lateral. La version mas
> reciente agrega movimiento libre en 4 direcciones y esta documentada en
> `docs/ARCADE_4_DIRECCIONES.md`.

## Problemas estructurales corregidos

- El jugador se movia principalmente en horizontal, lo que no encajaba con un shooter lateral clasico.
- El controlador conocia demasiados detalles: teclado, movimiento, spawn, colisiones y estado.
- Solo existia un enemigo activo, por lo que no habia presion arcade ni escalabilidad.
- La aparicion de enemigos estaba acoplada a la creacion manual desde el controlador.
- El movimiento de jugador, balas y enemigos no estaba centralizado.
- La vista dibujaba un unico enemigo, lo que limitaba el crecimiento a listas de entidades.

## Nueva arquitectura

- `game/input.py`: transforma eventos de Pygame en comandos simples.
- `game/movement.py`: centraliza traslacion y limites del mapa.
- `game/spawner.py`: controla la aparicion progresiva de enemigos.
- `game/controller.py`: coordina el game loop y las reglas principales.
- `game/view.py`: renderiza entidades, HUD y efectos visuales.
- `game/models.py`: define los datos principales del juego.
- `game/factories.py`: crea jugador, proyectiles y enemigos.

## Cambios implementados

- El jugador queda fijo en el lado izquierdo usando `player_x`.
- El jugador se mueve arriba y abajo con limites verticales.
- Las balas ahora avanzan hacia la derecha.
- Los enemigos aparecen desde la derecha.
- Hay multiples enemigos simultaneos.
- El spawn se acelera progresivamente con el nivel.
- Los enemigos tienen patrones `linear`, `zigzag` y `diagonal`.
- La dificultad aumenta por nivel: mas velocidad y menor tiempo entre spawns.
- Se conserva el sistema de vidas, puntuacion, record local y particulas.
- Se corrige la arquitectura para separar input, movimiento, spawn, estado y render.

## Decisiones tecnicas

- Se uso `InputHandler` para aislar Pygame del controlador. Si despues se agrega joystick, solo cambia este modulo.
- Se uso `MovementSystem` para aplicar DRY: jugador, balas y enemigos no repiten logica de traslacion.
- Se uso `EnemySpawner` para que el controlador no decida cada cuanto aparece un enemigo.
- Se mantuvo `EntityFactory` para facilitar nuevos enemigos y power-ups.
- Se mantuvieron `dataclass` porque el juego todavia necesita entidades simples y legibles.
- Se prefirio una arquitectura sencilla sobre herencia profunda para no volver el proyecto dificil de entender.

## Codigo clave

Input separado:

```python
class InputHandler:
    def read(self) -> InputCommand:
        command = InputCommand()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            command.vertical -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            command.vertical += 1
        return command
```

Movimiento centralizado:

```python
def move_player(self, player, vertical):
    player.rect.y += vertical * player.speed
    player.rect.x = self.settings.player_x
    self._clamp_vertical(player.rect)
```

Spawn progresivo:

```python
def update(self, level, current_enemy_count):
    if current_enemy_count >= self.settings.max_enemies:
        return []
    self.frames_until_spawn -= 1
    if self.frames_until_spawn > 0:
        return []
    self.frames_until_spawn = self._spawn_interval(level)
    return [self.factory.create_enemy(level)]
```

Colisiones con multiples enemigos:

```python
for bullet in self.bullets:
    for enemy in self.enemies:
        if enemy.alive and bullet.rect.colliderect(enemy.rect):
            bullets_to_remove.append(bullet)
            self._destroy_enemy(enemy)
            break
```

## Escalabilidad

Para agregar nuevos enemigos:

- Agrega un nuevo patron en `MovementSystem.move_enemy`.
- Ajusta `EntityFactory.create_enemy` para seleccionarlo.
- Opcionalmente cambia su color o forma en `GameView._enemy_surface_for_pattern`.

Para agregar power-ups:

- Crea un modelo `PowerUp` en `game/models.py`.
- Agrega una factory `create_power_up`.
- Crea un `PowerUpSpawner` parecido a `EnemySpawner`.
- Dibuja power-ups en `GameView`.
- Detecta colision con el jugador en `GameController`.

Para agregar niveles:

- Usa `state.level` como entrada para velocidad, spawn, tipos de enemigos y fondo.
- Separa reglas por nivel si la complejidad crece.

## Sugerencias futuras

- Agregar disparo cargado o doble disparo.
- Agregar enemigos con salud.
- Agregar enemigos que disparen hacia el jugador.
- Agregar invulnerabilidad corta tras recibir dano.
- Agregar menu, pausa y pantalla de instrucciones.
- Agregar sonidos para disparos, impactos y fin de partida.
- Agregar sprites en `assets/images/` y sonidos en `assets/sounds/`.
- Agregar pruebas unitarias para `MovementSystem`, `EnemySpawner` y `ProgressStorage`.
