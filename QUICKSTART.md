# INSTALACION Y PRIMER RUN

## Quick Start

### 1. Instalar Dependencias

cd camera-roguelike
python -m venv .venv
pip install -r requirements.txt

### 2. Generar Assets

python generate_assets.py

Esto crea sprites de colores en assets/ para poder jugar sin descargar nada.

### 3. Ejecutar Juego

python src/main.py

---

## Primer Test

Lo que veras:
- Ventana con tu camara en la esquina inferior derecha
- Un cuadrado azul (tu jugador)
- Cuadrados rojos (enemigos)

Lo que haces:
1. Mueve la mano - el jugador se mueve
2. Puno cerrado - ataca
3. Palma abierta - defiende
4. 2 dedos levantados - dodge roll

Teclas: D = Debug, ESC = Salir

---

## Lo que ya esta listo

### Codigo
- Toda la logica del juego (7 archivos Python)
- Sistema de camara + MediaPipe
- Enemigos con IA
- Colisiones y sistema de dano
- UI HUD completa
- 5 niveles con progresion

### Documentacion
- README.md - descripcion general
- ARQUITECTURA.md - diseno tecnico
- CONTROLES.md - mapeo de gestos
- CHANGELOG.md - version history
- SKILL.md - competencias demostradas
- CREDITS.md - atribuciones de assets

---

## Repositorio GitHub

https://github.com/Eljosek/camera-roguelike

git clone https://github.com/Eljosek/camera-roguelike.git

---

## Troubleshooting

ImportError pygame: pip install pygame
No me detecta la mano: acercate a la camara, mejor iluminacion
Juego lento: baja CAMERA_WIDTH y SCREEN_WIDTH en config.py

---

## Documentacion Importante

Antes de modificar, lee:
1. ARQUITECTURA.md - Como funciona todo
2. CONTROLES.md - Gestos y mappeo
3. config.py - Que puedes cambiar
4. CHANGELOG.md - Versiones y TODOs
