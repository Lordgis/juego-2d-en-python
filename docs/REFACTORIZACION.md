# Refactorizacion del proyecto

> Nota: este documento describe la primera refactorizacion modular. La version
> actual del juego fue evolucionada a un shooter arcade lateral. Para la mejora
> mas reciente revisa `docs/SHOOTER_ARCADE.md`.

## Problemas encontrados

- `main.py` concentraba toda la responsabilidad: configuracion, entrada de teclado, reglas del juego, dibujo, colisiones y reinicio.
- Habia muchas variables globales, lo que dificultaba probar o ampliar el juego sin efectos secundarios.
- La logica de juego y la presentacion estaban mezcladas. Por ejemplo, el mismo archivo decidia colisiones y tambien aplicaba `pygame.transform.rotate`.
- La creacion de jugador, enemigo y balas no estaba centralizada.
- El sistema de puntuacion existia de forma minima, pero no habia niveles, record ni progreso persistente.
- Habia riesgo de errores al modificar listas durante revisiones de colision.
- No existia manejo de errores para dependencias faltantes ni guardado de progreso.

## Nueva estructura del proyecto

```text
proyecto PG/
|-- main.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- docs/
|   `-- REFACTORIZACION.md
`-- game/
    |-- __init__.py
    |-- colors.py
    |-- controller.py
    |-- events.py
    |-- factories.py
    |-- models.py
    |-- settings.py
    |-- storage.py
    `-- view.py
```

## Arquitectura aplicada

Se uso una separacion similar a MVC:

- Modelo: `game/models.py` contiene estructuras de datos como `Player`, `Bullet`, `Enemy`, `Particle` y `GameState`.
- Vista: `game/view.py` dibuja la pantalla, HUD, jugador, enemigo, balas, particulas y transformaciones visuales.
- Controlador: `game/controller.py` recibe eventos, actualiza reglas, mueve entidades, detecta colisiones y coordina la vista.

Esta separacion mejora el principio de responsabilidad unica: cada modulo tiene
un motivo claro para cambiar.

## Principios SOLID aplicados

- Responsabilidad unica: cada archivo tiene una tarea definida.
- Abierto/cerrado: se pueden agregar nuevos enemigos o balas ampliando la factory sin reescribir todo el controlador.
- Sustitucion de Liskov: las entidades son datos simples y consistentes; futuras variantes pueden mantener la misma interfaz basica.
- Segregacion de interfaces: no se fuerza a las clases a implementar metodos que no necesitan.
- Inversion de dependencias: `GameController` trabaja con servicios simples como `EntityFactory`, `EventBus` y `ProgressStorage`, en vez de crear todo de forma desordenada.

## Patrones usados

- Factory: `EntityFactory` centraliza la creacion de jugador, balas y enemigos.
- Observer: `EventBus` permite publicar el evento `enemy_destroyed` y crear particulas sin mezclar esa reaccion con la colision.
- Configuracion centralizada: `SETTINGS` evita constantes repetidas y facilita balancear el juego.

No se uso Singleton como patron formal porque para este proyecto seria mas ruido
que beneficio. `SETTINGS` cumple la necesidad de configuracion compartida sin
agregar complejidad innecesaria.

## Codigo refactorizado clave

Punto de entrada limpio en `main.py`:

```python
def main():
    try:
        from game.controller import GameController
    except ModuleNotFoundError as error:
        if error.name == "pygame":
            print("Pygame no esta instalado.")
            print("Ejecuta: py -3 -m pip install -r requirements.txt")
            return
        raise

    game = GameController()
    game.run()
```

Modelo simple en `game/models.py`:

```python
@dataclass
class Player:
    rect: pygame.Rect
    speed: int
    lives: int
    facing_right: bool = True
```

Factory en `game/factories.py`:

```python
def create_enemy(self, level: int) -> Enemy:
    speed = self.settings.enemy_base_speed + (level - 1) * self.settings.enemy_speed_per_level
    rect = pygame.Rect(x, y, self.settings.enemy_width, self.settings.enemy_height)
    return Enemy(rect=rect, speed=speed)
```

Regla de colision en `game/controller.py`:

```python
for bullet in self.bullets:
    if bullet.rect.colliderect(self.enemy.rect):
        hit_bullet = bullet
        break

if hit_bullet is not None:
    self.bullets.remove(hit_bullet)
    self.enemy.alive = False
    self._add_score(self.settings.points_per_enemy)
    self.events.publish("enemy_destroyed", self.enemy.rect.center)
```

Presentacion separada en `game/view.py`:

```python
def render(self, state, player, bullets, enemy, particles):
    self.screen.fill(colors.BLACK)
    self._draw_sheared_panel(25, self.settings.screen_height - 45)
    self._draw_particles(particles)
    self._draw_player(player)
    self._draw_bullets(bullets)
    self._draw_enemy(enemy)
    self._draw_hud(state, player)
```

## Transformaciones geometricas conservadas

- Traslacion: jugador, balas, enemigo y particulas cambian sus coordenadas en `game/controller.py`.
- Escalacion: el enemigo se reduce al morir con `pygame.transform.scale` en `game/view.py`.
- Rotacion: el enemigo gira al morir con `pygame.transform.rotate` en `game/view.py`.
- Reflexion: el jugador se invierte horizontalmente con `pygame.transform.flip` en `game/view.py`.
- Cizallamiento: el panel inferior se dibuja como paralelogramo en `_draw_sheared_panel`.

## Mejoras implementadas

- Proyecto dividido en modulos reutilizables.
- Entrada principal limpia y con manejo de error si falta Pygame.
- Configuracion centralizada en `game/settings.py`.
- Estado del juego separado en `GameState`.
- Entidades representadas con `dataclass`.
- Factory para crear entidades.
- EventBus para desacoplar eventos visuales.
- Record local persistente en `data/progress.json`.
- Sistema de niveles: cada 50 puntos aumenta el nivel.
- Dificultad progresiva: el enemigo se mueve mas rapido al subir de nivel.
- HUD ampliado con vidas, puntos, nivel y record.
- Particulas al destruir enemigo.
- Correccion de colision para evitar que un enemigo destruido pueda quitar vida en el mismo cuadro.
- `.gitignore` para ignorar archivos generados y progreso local.

## Recomendaciones futuras

- Agregar varios tipos de enemigos usando la misma `EntityFactory`.
- Crear una clase base para enemigos si aparecen comportamientos distintos.
- Agregar sonidos en una carpeta `assets/sounds/`.
- Agregar imagenes o sprites en `assets/images/`.
- Crear una pantalla de menu y otra de pausa.
- Agregar pruebas unitarias para `ProgressStorage`, calculo de niveles y colisiones.
- Separar escenas en `MenuScene`, `GameScene` y `GameOverScene` si el proyecto crece.
- Guardar mas datos de progreso, por ejemplo nivel maximo alcanzado.
- Agregar power-ups como doble disparo, escudo o vida extra.
