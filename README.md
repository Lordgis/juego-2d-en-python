# Shooter arcade 4 direcciones con Pygame

Juego arcade 2D en Python con Pygame. El jugador puede moverse libremente por
la pantalla en cuatro direcciones, disparar proyectiles y esquivar enemigos con
patrones de movimiento progresivamente mas exigentes.

## Ejecutar

Instala dependencias:

```bash
py -3 -m pip install -r requirements.txt
```

Ejecuta el juego:

```bash
py -3 main.py
```

## Controles

- W o flecha arriba: mover hacia arriba.
- S o flecha abajo: mover hacia abajo.
- A o flecha izquierda: mover hacia la izquierda.
- D o flecha derecha: mover hacia la derecha.
- Barra espaciadora: disparar.
- R: reiniciar cuando termina la partida.

## Funcionalidades

- Movimiento libre en 4 direcciones.
- Movimiento diagonal normalizado para evitar velocidad extra en diagonal.
- Movimiento restringido a los limites de la pantalla.
- Input centralizado en `InputHandler`.
- Movimiento centralizado en `MovementSystem`.
- Proyectiles horizontales.
- Multiples enemigos simultaneos.
- Patrones enemigos: lineal, zig-zag y seguimiento parcial del jugador.
- Spawn progresivo con dificultad creciente.
- Colisiones bala-enemigo y jugador-enemigo.
- Sistema de vidas, puntuacion, niveles y record local.
- Efectos visuales de particulas.

## Estructura

```text
proyecto PG/
|-- main.py
|-- requirements.txt
|-- README.md
|-- docs/
|   |-- ARCADE_4_DIRECCIONES.md
|   |-- SHOOTER_ARCADE.md
|   `-- REFACTORIZACION.md
`-- game/
    |-- controller.py
    |-- input.py
    |-- movement.py
    |-- spawner.py
    |-- view.py
    |-- models.py
    |-- factories.py
    |-- events.py
    |-- storage.py
    |-- settings.py
    |-- colors.py
    `-- __init__.py
```

## Documentacion

- `docs/ARCADE_4_DIRECCIONES.md`: analiza la refactorizacion actual.
- `docs/SHOOTER_ARCADE.md`: explica la evolucion anterior a shooter lateral.
- `docs/REFACTORIZACION.md`: conserva la primera refactorizacion modular.
# juego-2d-en-python
