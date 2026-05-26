# 🔥 Infierno de Magos

Un videojuego 2D de acción basado en **reconocimiento de gestos con cámara web** usando MediaPipe.

## 🎮 Descripción

Controla un guerrero con **una sola mano** frente a la cámara web:
- **Posición de la palma** = Movimiento del personaje
- **Puño cerrado** = Ataque/Golpe

Sobrevive **5 rondas progresivas** de enemigos mágicos y derrota al **Gran Mago Oscuro** en la batalla final.

## ✨ Características

- ✅ Detección de manos en tiempo real con MediaPipe
- ✅ Sistema de **combos x1 a x8** (multiplicador por kills en cadena)
- ✅ Persistencia de **high score**
- ✅ Interfaz moderna con efectos visuales (estrellas, glow, animaciones)
- ✅ Sistema de **5 rondas** con dificultad progresiva
- ✅ Efectos de sonido (se descargan por separado)
- ✅ Documentación técnica completa (LaTeX)

## 📋 Requisitos

- **Python** 3.11+ (recomendado 3.14.3)
- **Cámara web** con resolución ≥ 1280×720
- **Windows** (7 o superior)
- **2+ GB RAM**

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/Eljosek/camera-roguelike.git
cd Infierno_de_Magos
```

### 2. Crear entorno virtual

```bash
python -m venv .venv
.venv\Scripts\Activate  # Windows
```

### 3. Instalar dependencias

```bash
pip install pillow mediapipe
```

### 4. Descargar archivos de sonido (opcional)

Los sonidos se descargan por separado de sitios como:
- [Freesound.org](https://freesound.org)
- [OpenGameArt.org](https://opengameart.org)
- [Pixabay Sound Effects](https://pixabay.com/es/sound-effects/)
- [Mixkit](https://mixkit.co)

Busca estos efectos y guarda como `.wav` en `Infierno_de_Magos/assets/sounds/`:
- `attack.wav` - Sonido de ataque
- `hurt.wav` - Sonido de daño
- `enemy_die.wav` - Enemigo muere
- `round_start.wav` - Inicia ronda
- `round_win.wav` - Ronda completada
- `game_over.wav` - Fin del juego
- `victory.wav` - Victoria
- `menu_click.wav` - Click de botón

Si falta algún archivo, el juego usará beeps de fallback.

## ▶️ Ejecución

```bash
python main.py
```

### Atajos de teclado
- **F11** - Pantalla completa / Ventanado
- **Escape** - Salir de pantalla completa
- **ALT+F4** - Cerrar aplicación

## 📁 Estructura del Proyecto

```
Infierno_de_Magos/
├── main.py                    # Punto de entrada
├── README.md                  # Este archivo
├── DOCUMENTACION_TECNICA.tex  # Documentación técnica (LaTeX)
├── src/
│   ├── main.py               # Punto de entrada
│   ├── menu.py               # Pantallas (UI/UX)
│   ├── game.py               # Motor del juego
│   ├── player.py             # Personaje principal
│   ├── enemies.py            # Enemigos
│   ├── rounds.py             # Sistema de rondas
│   ├── hand_tracking.py      # Detección de manos
│   ├── sounds.py             # Sistema de audio
│   ├── utils.py              # Constantes y utilidades
│   └── hand_landmarker.task  # Modelo MediaPipe
└── assets/
    ├── sounds/               # Archivos .wav (usuario descarga)
    ├── backgrounds/          # Fondos del juego
    ├── sprites/              # Sprites de personajes
    ├── highscore.dat         # High score (auto-generado)
```

## 🎯 Cómo Jugar

1. **Posiciónate frente a la cámara** (webcam a la altura de la cabeza)
2. **Palma abierta** = Mueve el guerrero
3. **Puño cerrado** = Ataca enemigos
4. **Sobrevive 5 rondas** y derrota al jefe final
5. **Maximiza combos** para más puntos

### Sistema de Combos
- Mata enemigos en cadena (ventana de 2 segundos)
- Cada kill consecutivo: x1, x2, x3... hasta x8
- Puntaje = 100 × multiplicador

### Rangos Finales
- **S (MAESTRO)** ≥ 5000 pts 🥇
- **A (EXPERTO)** ≥ 3000 pts 🥈
- **B (APRENDIZ)** ≥ 1500 pts 🥉
- **C (NOVATO)** < 1500 pts

## 📚 Documentación

Para detalles técnicos completos, consulta:
- **DOCUMENTACION_TECNICA.tex** - 1095 líneas de documentación en LaTeX
- Contiene: arquitectura, componentes, mecánicas, UI/UX, instalación, matemáticas

Para compilar a PDF:
```bash
pdflatex DOCUMENTACION_TECNICA.tex
```

## 🛠️ Tecnologías Utilizadas

| Componente | Tecnología |
|-----------|-----------|
| Lenguaje | Python 3.14.3 |
| GUI | Tkinter (Canvas) |
| Visión | MediaPipe Tasks API |
| Imágenes | Pillow (PIL) |
| Audio | winsound |
| Threading | Python threading |

## 📊 Estadísticas del Código

- **1950 líneas** de código Python
- **21 clases** y **funciones**
- **9 módulos** independientes
- **5 pantallas** de UI (Splash, Menu, Instructions, Game, Victory)

## 🎓 Proyecto Académico

**Autor:** Jose Miguel Herrera Gutierrez  
**Universidad:** Universidad Tecnológica de Pereira  
**Curso:** Computación Gráfica - 2026-1  
**Tipo:** Proyecto Final

## 📝 Licencia

Este proyecto es de uso educativo.

## 🚨 Solución de Problemas

### No se detecta la mano
- ✅ Asegúrate que la cámara tenga buena iluminación frontal
- ✅ Posiciona la mano claramente visible en el centro
- ✅ Verifica que la cámara tenga resolución ≥ 1280×720

### Sin sonido
- ✅ Descarga los archivos .wav en `assets/sounds/`
- ✅ El juego funciona con beeps de fallback si faltan archivos

### El juego se ve pequeño
- ✅ Presiona F11 para pantalla completa
- ✅ Redimensiona la ventana manualmente

## 🤝 Contribuciones

Para reportar bugs o sugerir mejoras, abre un issue en GitHub.

---

**¡Que disfrutes Infierno de Magos! 🔥⚔️**
