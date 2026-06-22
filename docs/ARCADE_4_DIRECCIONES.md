# Refactorizacion: shooter arcade 4 direcciones

## Errores estructurales detectados

- El movimiento del jugador estaba limitado al eje vertical y ademas fijaba `player_x` en cada cuadro.
- El input solo devolvia `vertical`, por lo que no podia representar movimiento horizontal ni diagonal.
- El movimiento de enemigos no recibia al jugador, asi que no podia existir seguimiento parcial.
- Algunos nombres y patrones todavia venian de la version lateral anterior, como `diagonal`.
- La posicion dependia solo de `pygame.Rect`, que usa enteros y pierde suavidad cuando se normaliza movimiento diagonal.
- En una colision bala-enemigo se podia disparar el evento visual dos veces si la destruccion y el efecto no estaban separados.

## Por que eran un problema

- Limitar el jugador a un eje reduce la jugabilidad arcade y contradice el objetivo de movimiento libre.
- Mezclar teclas directamente con reglas del juego dificulta agregar controles alternativos como joystick.
- Sin vector de movimiento no se pueden presionar varias teclas de forma natural.
- Si el movimiento diagonal no se normaliza, el jugador se mueve mas rapido en diagonal que en linea recta.
- Sin posicion flotante, los movimientos suaves pierden precision cuadro a cuadro.
- Si destruir un enemigo tambien siempre otorga puntos, un choque con el jugador podria premiar una accion negativa.

## Mejoras implementadas

- `InputCommand` ahora tiene `horizontal` y `vertical`.
- `InputHandler` permite WASD y flechas simultaneas.
- `MovementSystem.move_player` usa `pygame.Vector2` y normaliza diagonales.
- El jugador puede moverse arriba, abajo, izquierda y derecha.
- El jugador queda limitado con `rect.clamp_ip` dentro de la pantalla.
- `Player`, `Bullet` y `Enemy` ahora guardan `position` como `pygame.Vector2`.
- Los proyectiles mantienen movimiento horizontal hacia la derecha.
- Enemigos multiples siguen apareciendo con `EnemySpawner`.
- Se agrego el patron `tracking`, que sigue parcialmente la posicion vertical del jugador.
- Se mantiene `linear` y `zigzag` como patrones simples.
- Se separo desactivar enemigo de sumar puntos.
- Choque jugador-enemigo quita vida y muestra efecto visual, pero no suma puntos.

## Responsabilidades por modulo

- `game/input.py`: solo interpreta teclado y eventos.
- `game/movement.py`: solo mueve entidades y aplica limites.
- `game/spawner.py`: solo decide cuando crear enemigos.
- `game/factories.py`: solo crea entidades inicializadas.
- `game/controller.py`: coordina sistemas, colisiones, puntuacion y vidas.
- `game/view.py`: solo dibuja el estado actual.
- `game/models.py`: define datos de jugador, bala, enemigo, particula y estado.

## Codigo clave

Input con multiples teclas:

```python
if keys[pygame.K_LEFT] or keys[pygame.K_a]:
    command.horizontal -= 1
if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
    command.horizontal += 1
if keys[pygame.K_UP] or keys[pygame.K_w]:
    command.vertical -= 1
if keys[pygame.K_DOWN] or keys[pygame.K_s]:
    command.vertical += 1
```

Movimiento 4 direcciones normalizado:

```python
direction = pygame.Vector2(horizontal, vertical)
if direction.length_squared() > 0:
    direction = direction.normalize()

player.position += direction * player.speed
```

Seguimiento parcial del jugador:

```python
target_y = player.rect.centery - enemy.rect.height / 2
enemy.position.y += (target_y - enemy.position.y) * self.settings.enemy_tracking_strength
```

Colision bala-enemigo:

```python
if enemy.alive and bullet.rect.colliderect(enemy.rect):
    bullets_to_remove.append(bullet)
    self._destroy_enemy(enemy)
```

Colision jugador-enemigo:

```python
if enemy.alive and enemy.rect.colliderect(self.player.rect):
    self._disable_enemy(enemy)
    self.events.publish("enemy_destroyed", enemy.rect.center)
    self._lose_life()
```

## Justificacion tecnica

- `InputHandler` cumple SRP porque ninguna regla de juego lee directamente el teclado.
- `MovementSystem` cumple DRY porque jugador, balas y enemigos sincronizan posicion y `Rect` desde un solo lugar.
- `EnemySpawner` permite modificar frecuencia, maximo de enemigos o tipos sin tocar renderizado.
- `EntityFactory` deja listo el proyecto para nuevos tipos de enemigos, balas o power-ups.
- `Vector2` mejora fluidez sin perder las colisiones simples de `pygame.Rect`.
- `GameController` queda como orquestador, no como una clase que lo hace absolutamente todo.

## Escalabilidad

Para nuevos enemigos:

- Agrega un nuevo valor en `pattern`.
- Implementa su movimiento en `MovementSystem.move_enemy`.
- Ajusta la seleccion en `EntityFactory.create_enemy`.
- Si necesita apariencia distinta, ajusta `GameView._enemy_surface_for_pattern`.

Para power-ups:

- Crea `PowerUp` en `models.py`.
- Crea `create_power_up` en `factories.py`.
- Agrega un `PowerUpSpawner`.
- Mueve power-ups en `MovementSystem`.
- Revisa colision jugador-power-up en `GameController`.

Para niveles:

- Usa `state.level` para modificar spawn, velocidad, tipos de enemigos y recompensas.
- Si crece mucho, crea un `LevelManager`.

## Mejoras futuras recomendadas

- Agregar invulnerabilidad temporal tras recibir dano.
- Agregar barra de salud en vez de solo vidas.
- Permitir disparo en la direccion de movimiento o con mouse.
- Agregar enemigos que disparen.
- Agregar power-ups de escudo, doble disparo y velocidad.
- Crear escenas separadas: menu, pausa, juego y game over.
- Agregar assets en `assets/images/` y `assets/sounds/`.
- Agregar pruebas para `MovementSystem`, `EnemySpawner` y `ProgressStorage`.
