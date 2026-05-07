# CONTROLES - Mapeo de Gestos

## Detección de Manos

El juego usa **MediaPipe Hands** para detectar:
- Posición de la mano
- Orientación de dedos
- Velocidad de movimiento

---

## Gestos Implementados

### 1. **MOVIMIENTO**
**Gesto:** Posición de mano en pantalla

```
Camara        Juego
+---------+        +--------------+
| (mano)  |   ->  | (jugador)    |
+---------+        +--------------+
```

- Mano arriba = jugador sube
- Mano abajo = jugador baja
- Mano izquierda = jugador va izq
- Mano derecha = jugador va derecha

**Nota:** La cámara es espejo (invertida)

---

### 2. **ATAQUE**
**Gesto:** Puno cerrado

```
Dedos extendidos: 0
Acción: ATACAR
```

**Mecánica:**
- Velocidad de la mano = poder del ataque
- Mano lenta = 10 daño
- Mano rápida = 60 daño
- Cooldown de 30 frames (0.5 seg)

---

### 3. **DEFENSA**
**Gesto:** Palma abierta

```
Dedos extendidos: 5
Acción: DEFENDER
```

**Mecánica:**
- Reduce daño recibido en 50%
- Jugador se detiene cuando defiende
- Mantener mientras atacan

---

### 4. **DODGE ROLL**
**Gesto:** Dos dedos levantados

```
Dedos extendidos: 2
Acción: DODGE
```

**Mecánica:**
- Salta en dirección contraria
- Invierte velocidad actual (-3x)
- Cooldown de 40 frames
- Evita enemigos cercanos

---

### 5. **USAR ITEM**
**Gesto:** Pulgar arriba

```
Solo pulgar levantado
Acción: ITEM
```

**Mecánica:**
- (Futuro) Usa pociones/items
- Actualmente sin implementar

---

## Tabla de Gestos

| Gesto | Dedos | Accion | Cooldown |
|-------|-------|--------|----------|
| Puno | 0 | Atacar | 30 frames |
| Palma | 5 | Defender | Continuo |
| V | 2 | Dodge | 40 frames |
| Pulgar | 1 | Item | - |
| Neutral | - | Mover | - |

---

## Configuracion de Sensibilidad

En `config.py`:

```python
GESTURE_PUNCH_THRESHOLD = 0.5       # Sensibilidad puño
GESTURE_OPEN_HAND_THRESHOLD = 0.7   # Sensibilidad palma
GESTURE_DODGE_THRESHOLD = 2         # Dedos para dodge

PLAYER_ATTACK_RANGE = 60            # Área de ataque
PLAYER_SPEED = 5                    # Velocidad movimiento

HAND_DETECTION_CONFIDENCE = 0.7     # Confianza MediaPipe (0-1)
```

---

## Consejos para Usar

### BIEN
- Mano relajada, dedos naturales
- Iluminación frontal clara
- Mano dentro del marco
- Movimientos lentos y controlados

### MAL
- Manos cerca (demasiado zoom)
- Iluminación lateral/oscuridad
- Manos fuera de pantalla
- Movimientos muy rápidos

---

## Troubleshooting

### "No me detecta la mano"
1. Acercate más a la cámara
2. Mejora iluminación (luz frontal)
3. Abre la mano más

### "Me detiene mientras ataco"
- Estás abriendo la mano (gesto de defensa)
- Mantén el puño cerrado

### "El jugador va loco"
- Lejano de cámara (zoom out)
- Reduce `HAND_DETECTION_CONFIDENCE` en config.py

### "Cooldown muy largo"
- Ajusta `PLAYER_ATTACK_COOLDOWN = 15` (más rápido)

---

## Como el Juego Lee tu Mano

1. **Captura:** OpenCV lee webcam
2. **Procesamiento:** MediaPipe detecta 21 puntos de la mano
3. **Análisis:** Calcula distancia entre dedos
4. **Clasificación:** Determina gesto (puño, palma, etc)
5. **Mapeo:** Convierte posición a coordenadas del juego
6. **Acción:** Ejecuta comando (mover, atacar, etc)

**Todo en ~16ms** (60 FPS)

---

## Notas Tecnicas

**MediaPipe Landmarks (21 puntos por mano):**
```
Muñeca (0)
├─ Pulgar (1-4)
├─ Índice (5-8)
├─ Medio (9-12)
├─ Anular (13-16)
└─ Meñique (17-20)
```

**Puntos clave usados:**
- Punto 9 = Centro de palma (para movimiento)
- Punto 4 = Punta de pulgar
- Puntos 8, 12, 16, 20 = Puntas de dedos
