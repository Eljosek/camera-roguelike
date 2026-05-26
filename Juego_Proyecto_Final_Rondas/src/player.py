"""
player.py - Clase Anim y clase Player (personaje principal).

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP

Anim: reproductor de animaciones con cache de PhotoImage por frame.
Player: controlado por la camara (MediaPipe mano izquierda/derecha).
"""

import math
import tkinter as tk
from PIL import ImageTk

from src.utils import (
    W, H, DT,
    WALK_LERP, PLAY_X_MIN, PLAY_X_MAX, PLAY_Y_MIN, PLAY_Y_MAX,
    SWORD_LENGTH, ATTACK_RADIUS, ATTACK_DUR, ATTACK_CD_MIN,
    PLAYER_HITW, PLAYER_HITH, PLAYER_MAX_HP,
    C_GOLD, C_RED,
    BOSS_IDLE_DIR, BOSS_WALK_DIR, BOSS_ATK_DIR, BOSS_HURT_DIR, BOSS_DEATH_DIR,
    load_png_sequence,
)
from src import sounds


# ---------------------------------------------------------------------------
# Anim
# ---------------------------------------------------------------------------

class Anim:
    """
    Reproductor de animacion frame-a-frame con cache de PhotoImage.

    El cache evita recrear PhotoImage cada frame cuando el indice no cambia,
    lo que reduce considerablemente el uso de CPU en el hilo de tkinter.
    """

    def __init__(self, frames, fps_anim=10, loop=True):
        if not frames:
            from src.utils import placeholder
            frames = [placeholder(120, 160)]
        self.frames   = frames
        self.fps_anim = fps_anim
        self.loop     = loop
        self.idx      = 0
        self._accum   = 0.0
        self.done     = False
        # Pre-calcula frames volteados (FLIP_LEFT_RIGHT = method 0)
        self._flipped = [f.transpose(method=0) for f in frames]
        # Cache de PhotoImage: (idx, flipped) -> ImageTk.PhotoImage
        self._tk_cache: dict = {}

    def update(self, dt):
        if self.done:
            return
        self._accum += dt
        per_frame = 1.0 / max(1, self.fps_anim)
        while self._accum >= per_frame:
            self._accum -= per_frame
            next_idx = self.idx + 1
            if next_idx >= len(self.frames):
                if self.loop:
                    self.idx = 0
                else:
                    self.done = True
                    break
            else:
                self.idx = next_idx

    def reset(self):
        self.idx    = 0
        self._accum = 0.0
        self.done   = False

    @property
    def current(self):
        return self.frames[self.idx]

    @property
    def current_flipped(self):
        return self._flipped[self.idx]

    def get_tk(self, flipped: bool = False) -> ImageTk.PhotoImage:
        """
        Devuelve ImageTk.PhotoImage del frame actual.
        Usa cache: solo crea una nueva instancia cuando cambia el indice.
        """
        key = (self.idx, flipped)
        if key not in self._tk_cache:
            fr = self._flipped[self.idx] if flipped else self.frames[self.idx]
            self._tk_cache[key] = ImageTk.PhotoImage(fr)
        return self._tk_cache[key]


def _clone_anim(src: Anim) -> Anim:
    """Crea un Anim con los mismos frames pero estado limpio."""
    a           = Anim(src.frames, src.fps_anim, src.loop)
    a._flipped  = src._flipped
    return a


# ---------------------------------------------------------------------------
# Cache de animaciones del jugador (singleton de modulo)
# ---------------------------------------------------------------------------

_player_anims_cache = None


def _load_player_anims():
    global _player_anims_cache
    if _player_anims_cache is not None:
        return _player_anims_cache

    SC = 1.2

    def _seq(folder, prefix, count, fps, loop=True):
        frames = load_png_sequence(folder, prefix, count, scale=SC)
        return Anim(frames, fps_anim=fps, loop=loop)

    _player_anims_cache = {
        "idle":  _seq(BOSS_IDLE_DIR,  "demon_idle_",   6, fps=8),
        "walk":  _seq(BOSS_WALK_DIR,  "demon_walk_",  12, fps=10),
        "atk":   _seq(BOSS_ATK_DIR,   "demon_cleave_",15, fps=14, loop=False),
        "hurt":  _seq(BOSS_HURT_DIR,  "demon_take_hit_", 5, fps=12, loop=False),
        "death": _seq(BOSS_DEATH_DIR, "demon_death_", 22, fps=10, loop=False),
    }
    return _player_anims_cache


# ---------------------------------------------------------------------------
# Player
# ---------------------------------------------------------------------------

class Player:
    """Personaje principal controlado por la mano izquierda (posicion 2D)."""

    _SCALE = 1.2

    def __init__(self):
        self.x  = float(W // 2)
        self.y  = float(H // 2 + 60)
        self.hp = PLAYER_MAX_HP
        self.score       = 0
        self.facing_right = True

        anims_raw   = _load_player_anims()
        self._anims = {k: _clone_anim(v) for k, v in anims_raw.items()}
        self._state = "idle"
        self._anim  = self._anims["idle"]

        self._atk_t  = 0.0
        self._cd_t   = 0.0
        self._inv_t  = 0.0
        self._blink  = False

        self._tk_ref = None   # mantiene referencia al PhotoImage activo

    # ------------------------------------------------------------------
    def _set_state(self, s):
        if self._state == s:
            return
        self._state = s
        self._anim  = self._anims[s]
        self._anim.reset()

    # ------------------------------------------------------------------
    def update(self, attacking, hx, hy, dt):
        if self._cd_t > 0:
            self._cd_t = max(0.0, self._cd_t - dt)
        if self._inv_t > 0:
            self._inv_t = max(0.0, self._inv_t - dt)
            self._blink = int(self._inv_t * 10) % 2 == 0
        else:
            self._blink = False

        if self._state == "death":
            self._anim.update(dt)
            return

        if self._state == "hurt":
            self._anim.update(dt)
            if self._anim.done:
                self._set_state("idle")
            return

        if self._state == "atk":
            self._atk_t -= dt
            self._anim.update(dt)
            if self._atk_t <= 0 or self._anim.done:
                self._set_state("idle")
            return

        if attacking and self._cd_t <= 0:
            self._set_state("atk")
            self._atk_t = ATTACK_DUR
            self._cd_t  = ATTACK_CD_MIN
            sounds.play_attack()
            return

        # hx, hy ya estan en coordenadas de pantalla (0..W, 0..H)
        tx = max(PLAY_X_MIN, min(PLAY_X_MAX, float(hx)))
        ty = max(PLAY_Y_MIN, min(PLAY_Y_MAX, float(hy)))
        dx = tx - self.x
        dy = ty - self.y
        self.x += dx * WALK_LERP
        self.y += dy * WALK_LERP
        self.x = max(PLAY_X_MIN, min(PLAY_X_MAX, self.x))
        self.y = max(PLAY_Y_MIN, min(PLAY_Y_MAX, self.y))

        if abs(dx) > 2:
            self.facing_right = dx > 0

        moving = abs(dx) > 4 or abs(dy) > 4
        self._set_state("walk" if moving else "idle")
        self._anim.update(dt)

    # ------------------------------------------------------------------
    def take_hit(self):
        if self._inv_t > 0:
            return
        self.hp -= 1
        self._inv_t = 1.5
        sounds.play_hurt()
        if self.hp <= 0:
            self._set_state("death")
        else:
            self._set_state("hurt")

    # ------------------------------------------------------------------
    @property
    def dead(self):
        return self._state == "death" and self._anim.done

    @property
    def is_attacking(self):
        return self._state == "atk"

    def attack_box(self):
        """Devuelve (cx, cy, r) del area de ataque."""
        dx = 1 if self.facing_right else -1
        cx = self.x + dx * (SWORD_LENGTH * 0.6)
        cy = self.y - PLAYER_HITH * 0.4
        return cx, cy, ATTACK_RADIUS

    def hitbox(self):
        return (self.x - PLAYER_HITW, self.x + PLAYER_HITW,
                self.y - PLAYER_HITH, self.y)

    # ------------------------------------------------------------------
    def draw(self, canvas):
        if self._blink:
            return

        tk_img = self._anim.get_tk(flipped=not self.facing_right)
        self._tk_ref = tk_img

        fr_w = self._anim.current.width
        fr_h = self._anim.current.height
        cx = int(self.x) - fr_w // 2
        cy = int(self.y) - fr_h
        canvas.create_image(cx, cy, anchor="nw", image=tk_img, tags=("game",))

        # Linea de espada durante ataque
        if self.is_attacking:
            dx = 1 if self.facing_right else -1
            ex = self.x + dx * SWORD_LENGTH
            ey = self.y - PLAYER_HITH * 0.45
            canvas.create_line(
                int(self.x), int(self.y - PLAYER_HITH * 0.45),
                int(ex), int(ey),
                fill=C_GOLD, width=4, tags=("game",)
            )
            ax, ay, ar = self.attack_box()
            canvas.create_oval(
                int(ax - ar * 0.3), int(ay - ar * 0.3),
                int(ax + ar * 0.3), int(ay + ar * 0.3),
                outline=C_GOLD, width=2, tags=("game",)
            )
