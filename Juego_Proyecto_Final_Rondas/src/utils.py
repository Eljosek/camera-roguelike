"""
utils.py - Constantes globales, rutas de assets y utilidades PIL.
Proyecto Final - Computacion Grafica 2026-1
Jose Miguel Herrera Gutierrez - Universidad Tecnologica De Pereira
"""

import os
from PIL import Image, ImageTk

# ---------------------------------------------------------------------------
# Raiz del proyecto (carpeta que contiene a /src/ y /assets/)
# ---------------------------------------------------------------------------

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def asset_path(*parts):
    """Devuelve la ruta absoluta a un archivo dentro de assets/."""
    return os.path.join(_ROOT, "assets", *parts)


# ---------------------------------------------------------------------------
# Rutas de sprites
# ---------------------------------------------------------------------------

BOSS_IDLE_DIR  = asset_path("sprites", "boss_demon", "01_demon_idle")     # 6 frames
BOSS_WALK_DIR  = asset_path("sprites", "boss_demon", "02_demon_walk")     # 12 frames
BOSS_ATK_DIR   = asset_path("sprites", "boss_demon", "03_demon_cleave")   # 15 frames
BOSS_HURT_DIR  = asset_path("sprites", "boss_demon", "04_demon_take_hit") # 5 frames
BOSS_DEATH_DIR = asset_path("sprites", "boss_demon", "05_demon_death")    # 22 frames

WIZ_IDLE_PATH  = asset_path("sprites", "evil_wizard", "Idle.png")
WIZ_RUN_PATH   = asset_path("sprites", "evil_wizard", "Run.png")
WIZ_ATK_PATH   = asset_path("sprites", "evil_wizard", "Attack1.png")
WIZ_HURT_PATH  = asset_path("sprites", "evil_wizard", "Take hit.png")
WIZ_DEATH_PATH = asset_path("sprites", "evil_wizard", "Death.png")

BG_PATH = asset_path("backgrounds", "0.png")

# ---------------------------------------------------------------------------
# Rutas de sonidos (archivos .wav opcionales)
# ---------------------------------------------------------------------------

SND_ATTACK       = asset_path("sounds", "attack.wav")
SND_HURT         = asset_path("sounds", "hurt.wav")
SND_ENEMY_DIE    = asset_path("sounds", "enemy_die.wav")
SND_ROUND_START  = asset_path("sounds", "round_start.wav")
SND_ROUND_WIN    = asset_path("sounds", "round_win.wav")
SND_GAME_OVER    = asset_path("sounds", "game_over.wav")
SND_VICTORY      = asset_path("sounds", "victory.wav")
SND_MENU_CLICK   = asset_path("sounds", "menu_click.wav")

# ---------------------------------------------------------------------------
# Dimensiones de pantalla y camara
# ---------------------------------------------------------------------------

W, H       = 1200, 700      # ventana
CAM_W, CAM_H = 240, 180    # preview de camara en HUD

# ---------------------------------------------------------------------------
# Tiempo
# ---------------------------------------------------------------------------

FPS = 60
DT  = 1.0 / FPS            # delta fijo de referencia (el loop usa perf_counter)

# ---------------------------------------------------------------------------
# Configuracion del personaje
# ---------------------------------------------------------------------------

WALK_LERP    = 0.12   # mas reactivo al movimiento de la mano
PLAY_X_MIN   = 60.0
PLAY_X_MAX   = 1140.0
PLAY_Y_MIN   = 60.0
PLAY_Y_MAX   = 610.0

SWORD_LENGTH  = 140
ATTACK_RADIUS = 160
ATTACK_DUR    = 0.40
ATTACK_CD_MIN = 0.45

PLAYER_HITW = 80
PLAYER_HITH = 180
PLAYER_MAX_HP = 5

# ---------------------------------------------------------------------------
# Configuracion de enemigos
# ---------------------------------------------------------------------------

WIZ_SCALE = 1.0    # Escala de los magos enemigos (mayor = mas grandes)
WIZ_HITW  = 70     # Hitbox horizontal (ajustada al tamanio mayor)
WIZ_HITH  = 160    # Hitbox vertical   (ajustada al tamanio mayor)

FLOOR_Y_WIZ = H - 110   # = 590

# ---------------------------------------------------------------------------
# Mano de control
# ---------------------------------------------------------------------------

MANO_MOV = "Left"   # mano para mover
MANO_ATK = "Right"  # mano para atacar

# ---------------------------------------------------------------------------
# Colores
# ---------------------------------------------------------------------------

C_BG     = "#0a1a0e"
C_GOLD   = "#e2c97e"
C_RED    = "#e03030"
C_ORANGE = "#ff6600"
C_GREEN  = "#30e060"
C_WHITE  = "#ffffff"
C_HUD_BG = "#0d1a0d"

# ---------------------------------------------------------------------------
# Cache global de PhotoImage (evita GC entre frames)
# ---------------------------------------------------------------------------

_tk_cache: dict = {}


def pil_to_tk(img: Image.Image) -> ImageTk.PhotoImage:
    """Convierte PIL.Image a PhotoImage y lo guarda en el cache global."""
    key = id(img)
    if key not in _tk_cache:
        _tk_cache[key] = ImageTk.PhotoImage(img)
    return _tk_cache[key]


def clear_tk_cache():
    """Limpia el cache al cambiar de pantalla."""
    _tk_cache.clear()


# ---------------------------------------------------------------------------
# Imagen de relleno (placeholder)
# ---------------------------------------------------------------------------

def placeholder(w: int, h: int, color: str = "#ff00ff") -> Image.Image:
    img = Image.new("RGBA", (w, h), color)
    return img


# ---------------------------------------------------------------------------
# Carga de secuencias de PNG individuales
# ---------------------------------------------------------------------------

def load_png_sequence(folder: str, prefix: str, count: int,
                      scale: float = 1.0) -> list:
    """
    Carga count PNGs de la forma {prefix}{i}.png desde folder.
    Escala con LANCZOS. Devuelve lista de PIL.Image (RGBA).
    """
    frames = []
    for i in range(1, count + 1):
        path = os.path.join(folder, f"{prefix}{i}.png")
        if not os.path.exists(path):
            frames.append(placeholder(100, 160))
            continue
        img = Image.open(path).convert("RGBA")
        if scale != 1.0:
            nw = max(1, int(img.width  * scale))
            nh = max(1, int(img.height * scale))
            img = img.resize((nw, nh), Image.LANCZOS)
        frames.append(img)
    return frames


# ---------------------------------------------------------------------------
# Carga de horizontal sprite strip
# ---------------------------------------------------------------------------

def load_hstrip(path: str, n_frames: int, scale: float = 1.0) -> list:
    """
    Carga un PNG horizontal de n_frames columnas.
    Devuelve lista de PIL.Image (RGBA).
    """
    if not os.path.exists(path):
        return [placeholder(80, 100) for _ in range(n_frames)]

    strip = Image.open(path).convert("RGBA")
    fw    = strip.width // n_frames
    fh    = strip.height
    frames = []
    for i in range(n_frames):
        frame = strip.crop((i * fw, 0, (i + 1) * fw, fh))
        if scale != 1.0:
            nw = max(1, int(fw    * scale))
            nh = max(1, int(fh    * scale))
            frame = frame.resize((nw, nh), Image.LANCZOS)
        frames.append(frame)
    return frames
