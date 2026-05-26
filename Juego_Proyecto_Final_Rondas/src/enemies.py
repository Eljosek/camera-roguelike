"""
enemies.py - WizardEnemy (enemigo mago grande) y Particle (efectos).

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP

Escala del mago: WIZ_SCALE = 1.0 (grande, visible, intimidante).
"""

import math
import random
from PIL import ImageTk

from src.utils import (
    W, H,
    WIZ_SCALE, WIZ_HITW, WIZ_HITH, FLOOR_Y_WIZ,
    C_RED, C_ORANGE, C_GREEN, C_WHITE,
    load_hstrip,
    WIZ_IDLE_PATH, WIZ_RUN_PATH, WIZ_ATK_PATH, WIZ_HURT_PATH, WIZ_DEATH_PATH,
)
from src.player import Anim, _clone_anim
from src import sounds


# ---------------------------------------------------------------------------
# Cache de animaciones del mago (singleton de modulo)
# ---------------------------------------------------------------------------

_wiz_anims_cache = None


def _load_wiz_anims():
    global _wiz_anims_cache
    if _wiz_anims_cache is not None:
        return _wiz_anims_cache

    def _strip(path, n, fps, loop=True):
        frames = load_hstrip(path, n, scale=WIZ_SCALE)
        return Anim(frames, fps_anim=fps, loop=loop)

    _wiz_anims_cache = {
        "idle":  _strip(WIZ_IDLE_PATH,  8, fps=8),
        "run":   _strip(WIZ_RUN_PATH,   8, fps=10),
        "atk":   _strip(WIZ_ATK_PATH,   8, fps=12, loop=False),
        "hurt":  _strip(WIZ_HURT_PATH,  3, fps=8,  loop=False),
        "death": _strip(WIZ_DEATH_PATH, 7, fps=8,  loop=False),
    }
    return _wiz_anims_cache


# ---------------------------------------------------------------------------
# WizardEnemy
# ---------------------------------------------------------------------------

class WizardEnemy:
    """
    Mago enemigo que persigue al jugador y ataca en cuerpo a cuerpo.
    Escala grande (WIZ_SCALE = 1.0) para mayor presencia visual.
    """

    _ATK_RANGE = 130   # distancia en px para iniciar ataque

    def __init__(self, x, facing_right=True, hp=2, speed=1.8, atk_cd=2.2):
        self.x            = float(x)
        self.y            = float(FLOOR_Y_WIZ)
        self.hp           = hp
        self._max_hp      = max(1, hp)
        self._speed       = speed
        self._atk_cd      = atk_cd
        self.facing_right = facing_right

        anims_raw   = _load_wiz_anims()
        self._anims = {k: _clone_anim(v) for k, v in anims_raw.items()}
        self._state = "run"
        self._anim  = self._anims["run"]

        self._cd_t          = 0.0
        self._just_attacked = False
        self._tk_ref        = None   # referencia al PhotoImage activo

    # ------------------------------------------------------------------
    def _set_state(self, s):
        if self._state == s:
            return
        self._state = s
        self._anim  = self._anims[s]
        self._anim.reset()

    # ------------------------------------------------------------------
    def update(self, player_x, player_y, dt):
        # Resetear flag al inicio de cada tick
        self._just_attacked = False

        if self._state == "death":
            self._anim.update(dt)
            return

        if self._state == "hurt":
            self._anim.update(dt)
            if self._anim.done:
                self._set_state("run")
            return

        if self._state == "atk":
            self._anim.update(dt)
            if self._anim.done:
                # El ataque se dispara justo cuando la animacion termina
                self._just_attacked = True
                self._cd_t = self._atk_cd
                self._set_state("idle")
            return

        dist = math.hypot(player_x - self.x, player_y - self.y)

        if self._cd_t > 0:
            self._cd_t -= dt

        if dist > self._ATK_RANGE:
            dx = player_x - self.x
            dy = player_y - self.y
            length = max(1.0, math.hypot(dx, dy))
            self.x += (dx / length) * self._speed
            self.y += (dy / length) * (self._speed * 0.3)
            self.y  = max(FLOOR_Y_WIZ - 60, min(FLOOR_Y_WIZ + 20, self.y))
            self.facing_right = dx > 0
            self._set_state("run")
        else:
            self._set_state("idle")
            if self._cd_t <= 0:
                self._set_state("atk")

        self._anim.update(dt)

    # ------------------------------------------------------------------
    def take_hit(self):
        if self._state == "death":
            return
        self.hp -= 1
        if self.hp <= 0:
            self._set_state("death")
            sounds.play_enemy_die()
        else:
            self._set_state("hurt")

    # ------------------------------------------------------------------
    @property
    def alive(self):
        if self._state != "death":
            return True
        return not self._anim.done

    @property
    def just_attacked(self):
        return self._just_attacked

    def hitbox(self):
        return (self.x - WIZ_HITW, self.x + WIZ_HITW,
                self.y - WIZ_HITH, self.y)

    # ------------------------------------------------------------------
    def draw(self, canvas):
        tk_img = self._anim.get_tk(flipped=not self.facing_right)
        self._tk_ref = tk_img

        fr_w = self._anim.current.width
        fr_h = self._anim.current.height
        cx = int(self.x) - fr_w // 2
        cy = int(self.y) - fr_h
        canvas.create_image(cx, cy, anchor="nw", image=tk_img, tags=("game",))

        # Barra de HP (muestra el ratio correcto)
        ratio  = max(0.0, self.hp / self._max_hp)
        bar_w  = 50
        bar_h  = 6
        bx     = int(self.x) - bar_w // 2
        by     = int(self.y) - fr_h - 12
        # Fondo gris
        canvas.create_rectangle(
            bx, by, bx + bar_w, by + bar_h,
            fill="#333333", outline="", tags=("game",))
        # Barra de vida (naranja si < 50%, rojo si < 25%)
        if ratio > 0:
            color = C_RED if ratio < 0.25 else (C_ORANGE if ratio < 0.5 else "#e25a5a")
            canvas.create_rectangle(
                bx, by, bx + int(bar_w * ratio), by + bar_h,
                fill=color, outline="", tags=("game",))


# ---------------------------------------------------------------------------
# Particle
# ---------------------------------------------------------------------------

class Particle:
    """Particula de efecto visual al impactar al enemigo."""

    def __init__(self, x, y, color="#e2c97e"):
        self.x     = x + random.uniform(-14, 14)
        self.y     = y + random.uniform(-14, 14)
        self.vx    = random.uniform(-90, 90)
        self.vy    = random.uniform(-150, -30)
        self.life  = random.uniform(0.35, 0.65)
        self._max  = self.life
        self.color = color
        self._size = random.uniform(3, 7)

    def update(self, dt):
        self.x    += self.vx * dt
        self.y    += self.vy * dt
        self.vy   += 300 * dt   # gravedad
        self.life -= dt

    @property
    def dead(self):
        return self.life <= 0

    def draw(self, canvas):
        alpha = max(0.0, self.life / self._max)
        r = int(self._size * alpha)
        if r < 1:
            return
        canvas.create_oval(
            int(self.x) - r, int(self.y) - r,
            int(self.x) + r, int(self.y) + r,
            fill=self.color, outline="", tags=("game",)
        )
