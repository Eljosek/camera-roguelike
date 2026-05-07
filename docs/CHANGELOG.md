# CHANGELOG - Camera Roguelike

## [0.1.0] - 2026-05-07

### Features Iniciales
- [x] Estructura base del proyecto
- [x] Detección de mano con MediaPipe
- [x] Mapeo de 4 gestos principales (punch, open_hand, dodge, thumb_up)
- [x] Movimiento del jugador guiado por cámara
- [x] Sistema de enemigos con IA simple
- [x] Colisiones entre jugador y enemigos
- [x] Sistema de ataque y defensa
- [x] UI HUD (salud, nivel, score, enemigos)
- [x] 5 niveles con progresión
- [x] Sistema de experiencia y niveles
- [x] Game Over / Victory screens
- [x] Sistema de spawn de oleadas

### Bugs Conocidos
- [ ] Detección inconsistente con poca luz
- [ ] Puede haber lag si cámara está lejana
- [ ] Gestos a veces confundibles

### Roadmap Proximas Versiones

#### [0.2.0] - Pulido Visual

- [ ] Sprites pixel art para jugador/enemigos
- [ ] Animaciones de caminar, atacar, muerte
- [ ] Tileset para niveles
- [ ] Efectos visuales (sangre, ataques, explosiones)
- [ ] Pantalla de carga entre niveles
- [ ] Transiciones suaves

#### [0.3.0] - Sonido y Feedback
- [ ] Música de fondo (loop)
- [ ] SFX de ataque, hit, muerte
- [ ] SFX de UI (click, levelup)
- [ ] Vibración gamepad (si aplica)

#### [0.4.0] - Contenido
- [ ] Más tipos de enemigos (5+)
- [ ] Items pickables (pociones, armas)
- [ ] Boss fights especiales
- [ ] Variación de niveles (temas)
- [ ] Generación procedimental avanzada

#### [0.5.0] - Mecánicas Avanzadas
- [ ] Sistema de habilidades especiales
- [ ] Multiplicadores de combo
- [ ] Leaderboard local
- [ ] Modo difícil (hard mode)
- [ ] Personajes alternativos

---

## Notas de Desarrollo

### Decisiones de Diseño

1. **Pygame en lugar de Godot**
   - Más fácil para integración con MediaPipe
   - Control fino sobre detección
   - Ideal para prototipado rápido

2. **Suavizado de Movimiento**
   - Deque de 5 frames previene jitter
   - Resultado: movimiento fluido y predecible

3. **IA Simple de Enemigos**
   - Detección de rango = 300 pixels
   - Persecución lineal hacía jugador
   - Suficiente para roguelike tipo Vampire Survivors

4. **Gestos Limitados a 4**
   - MediaPipe puede confundir gestos complejos
   - 4 gestos = fiable + suficiente
   - Fácil de enseñar a jugador

---

## Testing Notes

### Pruebas Realizadas
- OK: Detección de mano en múltiples ángulos
- OK: Suavizado de movimiento
- OK: Colisiones enemigo-jugador
- OK: Cooldowns de ataque
- OK: Progresión de niveles
- OK: Game over y victoria

### Entorno de Testing
- OS: Windows 10/11
- Python: 3.9+
- Webcam: 720p mínimo
- Iluminación: Normal a buena

---

## Performance Metrics

### Rendimiento Actual
- FPS: 60 (stable)
- Latencia cámara: ~50ms
- Memoria: ~150MB
- CPU: <20%

### Bottlenecks Conocidos
1. MediaPipe en CPU (sin GPU)
2. Renderizado sin optimizaciones (todo por frame)
3. No hay pooling de objetos

---

## Créditos de Versión 0.1.0
- Arquitectura: Canal de ideas del team
- Código base: Desarrollo rápido
- Assets: Placeholders (a reemplazar)

---

## Cómo Reportar Bugs

1. Describe qué hiciste
2. Describe qué pasó
3. Describe qué esperabas
4. Incluye logs si hay crashes

Ejemplo:
```
BUG: El jugador no se mueve
- Hice: Levanté la mano izquierda
- Pasó: El jugador se quedó en el mismo lugar
- Esperaba: Que se moviera hacia la izquierda
- Log: [ERROR] Hand detection confidence too low
```
