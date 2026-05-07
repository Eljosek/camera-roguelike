# ARQUITECTURA - Camera Roguelike

## Overview

El proyecto está organizado en **módulos independientes** que interactúan a través de una clase `Game` central.

```
Game
├── Camera (MediaPipe)
├── Player
├── LevelManager
│   └── Level
│       ├── Enemies
│       └── Spawner
└── UI
```

---

## Componentes Principales

### 1. **camera.py** - Detección y Gestos
Maneja la entrada del usuario mediante cámara web.

**Clase: CameraController**
- `get_hand_data()` → Captura frame + posición de mano
- `detect_gesture()` → Reconoce punch, open_hand, dodge
- `map_to_game_coords()` → Convierte (0-1) a coordenadas de pantalla
- `get_velocity()` → Calcula velocidad de movimiento

**Gestos Soportados:**
```python
"punch"      # Puño cerrado → Atacar
"open_hand"  # Palma abierta → Defender
"dodge"      # 2 dedos → Dodge roll
"thumb_up"   # Pulgar arriba → Item
"none"       # Sin gesto
```

**Suavizado:**
- Usa `deque` con 5 frames de historial
- Suaviza movimiento para evitar jitter
- Calcula velocidad para determinar poder de ataque

---

### 2. **player.py** - Jugador
Controla la lógica del personaje controlado.

**Clase: Player (pygame.sprite.Sprite)**
- `update()` → Aplica movimiento + gestos
- `attack()` → Realiza ataque (daño = velocidad)
- `dodge()` → Dodge roll con inversión de velocidad
- `take_damage()` → Recibe daño (50% si defiende)
- `add_exp()` → Sistema de progresión

**Atributos Clave:**
```python
health          # HP actual
max_health      # HP máximo
attacking       # bool si atacando
defending       # bool si defendiendo
attack_cooldown # frames hasta poder atacar de nuevo
level           # Nivel del jugador
exp             # Experiencia acumulada
```

**Mecánica de Daño:**
- Ataque base = 10 + (velocidad_mano * 50)
- Si defiende = daño recibido * 0.5
- Cooldown de 30 frames entre ataques

---

### 3. **enemy.py** - Enemigos e IA

**Clase: Enemy (pygame.sprite.Sprite)**
- Tipos: goblin, orc, skeleton, boss
- IA simple: detección → persecución → ataque
- Rango de detección: 300 pixels
- Movimiento suave hacia jugador

**Clase: EnemySpawner**
- Genera enemigos proceduralmente por nivel
- Más enemigos conforme sube dificultad
- Tipos varían por nivel

**Comportamientos:**
```python
detect_range = 300  # Empieza a perseguir
attack_range = 40   # Puede atacar
cooldown = 60       # Frames entre ataques
```

---

### 4. **level.py** - Gestión de Niveles

**Clase: Level**
- Contiene enemigos, items, tiles
- Detección de colisiones
- Oleadas de enemigos opcionales
- Jefes en niveles 2 y 4

**Clase: LevelManager**
- Progresión entre niveles
- Victoria cuando todos enemigos derrotados
- 5 niveles + 2 jefes

**Generación Procedimental:**
```python
Nivel 1: 5 goblins
Nivel 2: 8 goblins + orc (JEFE)
Nivel 3: 10 goblins + orcs + skeletons
Nivel 4: 12 mezcla (JEFE boss)
Nivel 5: 15 mezcla + boss fuerte
```

---

### 5. **ui.py** - Interfaz Gráfica

**Clase: UI**
- HUD: salud, nivel, score, enemigos
- Game Over / Victory screen
- Debug info (FPS, posición, velocidad)
- Pistas de controles

**Elementos Dibujados:**
```
┌─────────────────────────────────────┐
│ HP: 100/100  Level: 1  Score: 500   │ ← HUD superior
│                                     │
│         [Jugador]                   │
│      [Enemigos]                     │
│                                     │
│              Enemies: 5/8            │ ← Info enemigos
└─────────────────────────────────────┘
```

---

## Flujo de Ejecución

### Frame Principal (60 FPS)

```python
1. handle_events()
   └─ Teclas (ESC, D, SPACE)
   └─ Click cerrar

2. update()
   ├─ camera.get_hand_data()
   │  └─ Captura webcam + MediaPipe
   ├─ camera.detect_gesture()
   │  └─ Determina acción
   ├─ player.update(gesture)
   │  ├─ Movimiento suave
   │  ├─ Procesar ataque/defensa
   │  └─ Cooldowns
   ├─ level_manager.update()
   │  ├─ Actualizar enemigos
   │  ├─ Spawn oleadas
   │  └─ Revisar victoria
   └─ Revisar colisiones

3. draw()
   ├─ Fondo
   ├─ Enemigos
   ├─ Jugador
   ├─ HUD
   └─ Debug info
```

---

## Sistematica de Colisiones

**Detección:**
```python
# Colisión circulo rect
if attack_area.colliderect(enemy.rect):
    damage = player.attack()
    enemy.take_damage(damage)
```

**Daño al Jugador:**
- Solo si enemigo está en rango
- Cooldown de ataque previene spam
- Defensa reduce 50%

---

## Sistema de Progresión

**Experiencia y Niveles:**
```python
0 XP     → Nivel 1
100 XP   → Nivel 2 (+20 HP, +0.5 speed)
150 XP   → Nivel 3
225 XP   → Nivel 4
...
```

**Bonificaciones por Level Up:**
- +20 HP máximo
- +0.5 velocidad
- Recargar HP completo

---

## Configuración (config.py)

Todos los valores ajustables:

```python
# Movimiento
PLAYER_SPEED = 5
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768

# Combate
PLAYER_ATTACK_RANGE = 60
PLAYER_ATTACK_COOLDOWN = 30
ENEMY_ATTACK_COOLDOWN = 60

# Cámara
HAND_DETECTION_CONFIDENCE = 0.7
CAMERA_FPS = 30
```

Cambiar aquí es más fácil que en el código.

---

## Debug Mode

Presionar **D** para activar:
- FPS actual
- Posición del jugador
- Velocidad
- Salud
- Área de ataque (rectángulos rojos)

---

## Extensiones Futuras

### Fácil de Implementar
- [ ] Más tipos de enemigos
- [ ] Items pickables (salud, damage boost)
- [ ] Sonido y música
- [ ] Efectos visuales (partículas)
- [ ] Más niveles (random generation)

### Más Complejo
- [ ] Boss fights especiales
- [ ] Sistema de habilidades
- [ ] Leaderboard
- [ ] Guardado de progreso
- [ ] Múltiples personajes

---

## Notas de Implementación

**Por qué Pygame:**
- Fácil de usar con MediaPipe
- Excelente para pixel art
- Comunidad activa
- Documentación clara

**Por qué MediaPipe:**
- Rápido (real-time)
- Preciso (21 puntos por mano)
- Fácil de integrar
- Funciona sin GPU

**Optimizaciones Aplicadas:**
- Suavizado de posición (deque)
- Suavizado de velocidad
- Cooldowns para prevenir spam
- Detección de rango antes de ataque
