"""
sounds.py - Sistema de sonido con archivos .wav reales.

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP

Si el archivo .wav no existe, la funcion falla silenciosamente (sin error).
Coloca los archivos en assets/sounds/ con los nombres indicados.

Sonidos requeridos:
  attack.wav    - Ataque del jugador
  hurt.wav      - Jugador recibe danio
  enemy_die.wav - Enemigo muerto
  round_start.wav - Inicio de ronda
  round_win.wav   - Ronda completada
  game_over.wav   - Jugador pierde
  victory.wav     - Victoria final
  menu_click.wav  - Clic en menu

Busquedas recomendadas en YouTube / Freesound.org:
  attack.wav    -> "sword slash sound effect free" / "katana swing whoosh"
  hurt.wav      -> "player hurt sound effect 8bit" / "damage grunt hit sound"
  enemy_die.wav -> "enemy death sound effect rpg" / "monster die 8bit"
  round_start.wav -> "battle fanfare sound effect" / "round begin fight sound"
  round_win.wav   -> "level complete jingle sound effect" / "victory fanfare short 8bit"
  game_over.wav   -> "game over sound effect retro" / "defeat sound 8bit"
  victory.wav     -> "victory music short rpg" / "win fanfare orchestral short"
  menu_click.wav  -> "menu button click sound effect" / "UI click select sound"

  Descarga en formato WAV, 44100 Hz, mono o stereo.
  Guardalo en: Juego_Proyecto_Final_Rondas/assets/sounds/
"""

import os
import sys
import threading

from src.utils import (
    SND_ATTACK, SND_HURT, SND_ENEMY_DIE,
    SND_ROUND_START, SND_ROUND_WIN,
    SND_GAME_OVER, SND_VICTORY, SND_MENU_CLICK,
)

# Importacion condicional de winsound (solo Windows)
if sys.platform == "win32":
    import winsound as _winsound
    _WIN = True
else:
    _winsound = None
    _WIN = False

# ---------------------------------------------------------------------------
# Motor de reproduccion
# ---------------------------------------------------------------------------

def _play(path: str):
    """Reproduce un .wav de forma asincrona. Silencioso si no existe."""
    if not _WIN:
        return
    if not os.path.isfile(path):
        return
    flags = _winsound.SND_FILENAME | _winsound.SND_ASYNC | _winsound.SND_NODEFAULT

    def _t():
        try:
            _winsound.PlaySound(path, flags)
        except Exception:
            pass

    threading.Thread(target=_t, daemon=True).start()


# ---------------------------------------------------------------------------
# API publica
# ---------------------------------------------------------------------------

def play_attack():
    _play(SND_ATTACK)

def play_hurt():
    _play(SND_HURT)

def play_enemy_die():
    _play(SND_ENEMY_DIE)

def play_round_start():
    _play(SND_ROUND_START)

def play_round_complete():
    _play(SND_ROUND_WIN)

def play_game_over():
    _play(SND_GAME_OVER)

def play_victory():
    _play(SND_VICTORY)

def play_menu_select():
    _play(SND_MENU_CLICK)
