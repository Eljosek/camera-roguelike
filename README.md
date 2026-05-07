# Camera-Guided Roguelike

**Roguelike controlado por camara web** - Proyecto Final Computacion Grafica 2026

- **Deteccion:** MediaPipe Hand Tracking + OpenCV
- **Motor:** Pygame
- **Estilo:** Pixel Art Top-Down 16x16
- **Controles:** 100% por gestos de mano

---

## Concepto del Juego

Un roguelike tipo Vampire Survivors controlado con la mano detectada por camara web.
El jugador mueve su personaje moviendo la mano frente a la camara y usa gestos para atacar, defenderse y esquivar.

### Caracteristicas

- 5 niveles lineales con enemigos procedurales
- Gestos de ataque, defensa y dodge
- Sistema de experiencia y mejoras
- 2 jefes finales en niveles 2 y 4
- HUD pixel art completo
- Preview de camara en pantalla en tiempo real

---

## Quick Start

### 1. Instalar Dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Generar Assets

```powershell
python generate_assets.py
```

### 3. Ejecutar

```powershell
python src/main.py
```

---

## Controles

| Accion         | Gesto                          |
|----------------|--------------------------------|
| Movimiento     | Posicion de la mano            |
| Ataque         | Puno cerrado (velocidad=poder) |
| Defensa        | Palma abierta                  |
| Dodge          | 2 dedos levantados             |
| Usar Item      | Pulgar arriba                  |
| Salir          | ESC                            |

Tecla D activa modo debug de MediaPipe.

---

## Stack Tecnico

- Python 3.8+
- Pygame - Renderizado 2D
- MediaPipe - Deteccion de manos
- OpenCV - Captura de camara
- NumPy - Operaciones numericas
- Pillow - Generacion de assets placeholder

---

## Requisitos Academicos

**Computacion Grafica:**
- Renderizado 2D con Pygame
- Transformaciones (escala, rotacion)
- Deteccion de colisiones AABB
- Sprites animados por frames

**Vision por Computadora:**
- Captura de camara en tiempo real
- Deteccion de 21 puntos 3D con MediaPipe
- Mapeo a coordenadas de juego
- Reconocimiento de gestos por angulos

**Game Development:**
- Arquitectura MVC modular
- Sistema de eventos y estados
- Generacion procedimental de niveles
- Balanceo de dificultad progresivo

---

## Documentacion

- [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) - Diseno tecnico
- [docs/CONTROLES.md](docs/CONTROLES.md) - Gestos y mapeo
- [docs/CHANGELOG.md](docs/CHANGELOG.md) - Historial de cambios

---

## Autor

Jose Maria - Proyecto Final Computacion Grafica, Semestre 2026-1

Repositorio: https://github.com/Eljosek/camera-roguelike

---

## Licencia

Assets bajo licencias Creative Commons / Free Use (ver CREDITS.md).
