# SKILL.md - Camera Roguelike

## Descripcion del Proyecto

**Camera-Guided Roguelike Adventure** es un juego 2D pixel art que implementa:

1. **Vision por Computadora:** Deteccion de mano en tiempo real con MediaPipe
2. **Computacion Grafica:** Renderizado 2D con Pygame, animaciones sprite-based
3. **Game Development:** Arquitectura MVC, sistemas de fisica, IA de enemigos

Stack: Python 3.8+ + Pygame + OpenCV + MediaPipe + NumPy

---

## Competencias Demostradas

### Computacion Grafica
- Renderizado de sprites 2D con Pygame
- Sistema de capas (tiles, entidades, UI)
- Transformaciones geometricas (escala, rotacion, traslacion)
- Deteccion de colisiones AABB
- Gestion de camara y viewport
- Animaciones frame-by-frame

### Vision por Computadora
- Captura de video en tiempo real con OpenCV
- Deteccion de 21 puntos de la mano (MediaPipe Hands)
- Seguimiento (tracking) continuo con suavizado (deque)
- Reconocimiento de gestos por angulos entre articulaciones
- Mapeo de coordenadas de camara a espacio de juego

### Arquitectura de Software
- Patron MVC (Model-View-Controller)
- Separacion de responsabilidades (camera, player, level, ui)
- Configuracion centralizada (config.py)
- Sistema de estados (PLAYING, GAME_OVER)

### Game Design
- Progresion de dificultad por niveles
- Sistema de experiencia y puntaje
- Enemigos con IA de seguimiento
- Balanceo de dano y vida

---

## Estructura Tecnica

### src/camera.py - Vision por Computadora
- CameraController: captura frames, detecta mano, extrae gestos
- Suavizado de posicion con deque(maxlen=5)
- Gestos: puno, palma, dodge, pulgar arriba

### src/player.py - Entidad Jugador
- Movimiento proporcional basado en posicion de mano
- Sistema de ataque con cooldown
- Dano variable segun velocidad del gesto
- Area de ataque calculada por direccion

### src/enemy.py - IA de Enemigos
- Seguimiento del jugador con velocidad configurable
- Tipos: goblin (rapido), orc (tanque), skeleton, boss
- EnemySpawner: generacion por oleadas por nivel

### src/level.py - Gestion de Niveles
- 5 niveles con cantidad de enemigos creciente
- Jefes en niveles 2 y 4
- Deteccion de colisiones jugador/enemigo
- Progresion automatica al limpiar nivel

### src/ui.py - Interfaz Grafica
- HUD: barra de vida, experiencia, puntaje, nivel
- Overlay de camara en tiempo real (180x135)
- Pantalla de game over y victoria

---

## Controles Implementados

| Gesto              | Accion          | Implementacion                  |
|--------------------|-----------------|----------------------------------|
| Puno cerrado       | Ataque          | Dedos doblados < 45 grados       |
| Palma abierta      | Defensa         | Todos los dedos extendidos       |
| 2 dedos arriba     | Dodge           | Solo indice y medio extendidos   |
| Pulgar arriba      | Usar item       | Solo pulgar extendido            |
| Posicion mano      | Movimiento      | Mapeado a pantalla               |

---

## Repositorio

https://github.com/Eljosek/camera-roguelike
