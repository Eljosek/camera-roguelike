# Rondas del Mago — Proyecto Final Computacion Grafica

**Autor:** Jose Miguel Herrera Gutierrez  
**Universidad:** Universidad Tecnologica De Pereira  
**Materia:** Computacion Grafica — 2026-1

---

## Requisitos

- Python 3.10 o superior
- Webcam funcional

## Instalacion

```bash
cd Juego_Proyecto_Final_Rondas
pip install -r requirements.txt
```

## Como jugar

```bash
python main.py
```

## Controles

| Accion | Control |
|--------|---------|
| Mover al guerrero | Mano **izquierda** frente a la camara |
| Atacar | Cerrar el **puno derecho** |

## Agregar sonidos (opcionales)

Descarga archivos `.wav` (44100 Hz) y colocalos en `assets/sounds/`:

| Archivo | Busqueda en YouTube / Freesound |
|---------|--------------------------------|
| `attack.wav` | "sword slash sound effect free" |
| `hurt.wav` | "player hurt grunt damage sound effect" |
| `enemy_die.wav` | "enemy death rpg 8bit sound" |
| `round_start.wav` | "battle fanfare round start sound" |
| `round_win.wav` | "level complete jingle short 8bit" |
| `game_over.wav` | "game over retro 8bit sound effect" |
| `victory.wav` | "victory fanfare short orchestral rpg" |
| `menu_click.wav` | "UI menu button click select sound" |

> Si no hay archivo, el juego funciona igual (sin ese sonido).

## Estructura del proyecto

```
Juego_Proyecto_Final_Rondas/
├── main.py                   <- Punto de entrada
├── requirements.txt
├── assets/
│   ├── backgrounds/          <- Fondo del juego
│   ├── sprites/
│   │   ├── boss_demon/       <- Sprites del jugador (guerrero)
│   │   └── evil_wizard/      <- Sprites de los enemigos
│   └── sounds/               <- Archivos .wav (agregar aqui)
└── src/
    ├── utils.py              <- Constantes y funciones utilitarias
    ├── sounds.py             <- Reproduccion de sonidos (.wav)
    ├── hand_tracking.py      <- Deteccion de manos con MediaPipe
    ├── player.py             <- Logica y animacion del jugador
    ├── enemies.py            <- Logica y animacion de los enemigos
    ├── rounds.py             <- Sistema de rondas
    ├── game.py               <- Pantalla principal del juego
    └── menu.py               <- Menus e instrucciones
```
