"""
game.py - Pantalla principal del juego (optimizada).

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP

Optimizaciones clave:
  - El fondo se crea UNA VEZ como item de canvas ("bg") y nunca se borra.
  - Cada tick solo borra items de los tags "game", "hud" y "banner".
  - El timer usa time.perf_counter() para delta real (no se acumula drift).
  - PhotoImages guardadas como atributos de instancia (evita GC entre frames).
"""

import math
import random
import time
import tkinter as tk
from PIL import Image, ImageTk

from src.utils import (
    W, H, CAM_W, CAM_H, FPS,
    BG_PATH, C_BG, C_GOLD, C_RED, C_GREEN, C_WHITE, C_HUD_BG, C_ORANGE,
    PLAYER_MAX_HP, PLAYER_HITW, PLAYER_HITH,
    WIZ_HITW, WIZ_HITH,
    clear_tk_cache,
)
from src.player import Player
from src.enemies import WizardEnemy, Particle
from src.rounds import RoundManager, MAX_ROUNDS, SCORE_KILL, SCORE_ROUND_BONUS
from src import sounds


# ---------------------------------------------------------------------------
# HUD  (HP, puntaje, ronda, preview camara)
# ---------------------------------------------------------------------------

class HUD:
    _HEART_ON  = "\u2665"
    _HEART_OFF = "\u2661"
    _BAR_H     = 48

    def __init__(self, canvas: tk.Canvas, cam_w: int, cam_h: int):
        self._c    = canvas
        self._cw   = cam_w
        self._ch   = cam_h
        self._cam_tk = None   # referencia al PhotoImage de camara

    def draw(self, hp, score, round_num, enemies_alive, enemies_pending,
             frame_rgb):
        c = self._c

        # Barra superior
        c.create_rectangle(0, 0, W, self._BAR_H,
                            fill=C_HUD_BG, outline="", tags=("hud",))

        # HP (corazones)
        hearts = "  ".join(
            self._HEART_ON if i < hp else self._HEART_OFF
            for i in range(PLAYER_MAX_HP)
        )
        c.create_text(16, self._BAR_H // 2, text=hearts,
                      font=("Consolas", 18, "bold"),
                      fill=C_RED, anchor="w", tags=("hud",))

        # Puntaje
        c.create_text(W // 2, self._BAR_H // 2,
                      text=f"PUNTAJE: {score:,}",
                      font=("Consolas", 17, "bold"),
                      fill=C_GOLD, anchor="center", tags=("hud",))

        # Ronda / enemigos
        vivos = enemies_alive + enemies_pending
        c.create_text(W - 16, self._BAR_H // 2,
                      text=f"RONDA {round_num}/{MAX_ROUNDS}  |  ENEMIGOS: {vivos}",
                      font=("Consolas", 14, "bold"),
                      fill=C_WHITE, anchor="e", tags=("hud",))

        # Preview de camara (esquina inferior derecha)
        if frame_rgb is not None:
            from PIL import Image as _Im
            img = _Im.fromarray(frame_rgb)
            tk_img = ImageTk.PhotoImage(img)
            self._cam_tk = tk_img
            px = W - self._cw - 8
            py = H - self._ch - 8
            c.create_rectangle(px - 2, py - 2,
                                px + self._cw + 2, py + self._ch + 2,
                                outline=C_GOLD, width=2, tags=("hud",))
            c.create_image(px, py, anchor="nw", image=tk_img, tags=("hud",))


# ---------------------------------------------------------------------------
# Banner  (anuncio de ronda / mensajes)
# ---------------------------------------------------------------------------

class Banner:
    _DURATION = 2.5

    def __init__(self, canvas: tk.Canvas):
        self._c    = canvas
        self._text = ""
        self._sub  = ""
        self._t    = 0.0
        self._active  = False
        self._on_done = None

    def show(self, text, sub="", duration=None, on_done=None):
        self._text    = text
        self._sub     = sub
        self._t       = duration if duration is not None else self._DURATION
        self._active  = True
        self._on_done = on_done

    def update(self, dt):
        if not self._active:
            return
        self._t -= dt
        if self._t <= 0:
            self._active = False
            if self._on_done:
                self._on_done()

    @property
    def active(self):
        return self._active

    def draw(self):
        if not self._active:
            return
        c = self._c
        alpha_rect = "#00000099"
        c.create_rectangle(0, H // 2 - 70, W, H // 2 + 70,
                            fill="#0a0a0a", outline="", tags=("banner",))
        c.create_text(W // 2, H // 2 - 18,
                      text=self._text,
                      font=("Consolas", 36, "bold"),
                      fill=C_GOLD, anchor="center", tags=("banner",))
        if self._sub:
            c.create_text(W // 2, H // 2 + 26,
                          text=self._sub,
                          font=("Consolas", 18),
                          fill=C_WHITE, anchor="center", tags=("banner",))


# ---------------------------------------------------------------------------
# GameScreen  (Frame principal del juego)
# ---------------------------------------------------------------------------

class GameScreen(tk.Frame):

    def __init__(self, master, detector, on_game_over, on_victory):
        super().__init__(master, bg=C_BG, width=W, height=H)
        self.pack_propagate(False)

        self._detector    = detector
        self._on_game_over = on_game_over
        self._on_victory   = on_victory

        self._canvas = tk.Canvas(self, width=W, height=H,
                                 bg=C_BG, highlightthickness=0)
        self._canvas.pack()

        self._player    = None
        self._enemies   = []
        self._particles = []
        self._rounds    = None
        self._banner    = None
        self._hud       = None
        self._bg_tk     = None   # PhotoImage del fondo (permanente)

        self._state = "idle"   # idle | playing | paused
        self._t0    = 0.0      # perf_counter del ultimo tick
        self._round_clearing = False   # evita re-entradas en la logica de fin de ronda

    # ------------------------------------------------------------------
    def start(self):
        """Inicia una partida nueva."""
        clear_tk_cache()
        self._player    = Player()
        self._enemies   = []
        self._particles = []
        self._rounds    = RoundManager()
        self._banner    = Banner(self._canvas)
        self._hud       = HUD(self._canvas, CAM_W, CAM_H)

        self._load_background()
        self._combo       = 1
        self._combo_timer = 0.0
        self._state = "playing"
        self._round_clearing = False
        self._t0    = time.perf_counter()
        self._start_round(1)
        self._tick()

    # ------------------------------------------------------------------
    def _load_background(self):
        """Carga el fondo una sola vez y lo coloca como item permanente."""
        try:
            img = Image.open(BG_PATH).convert("RGBA").resize((W, H), Image.LANCZOS)
        except Exception:
            img = Image.new("RGBA", (W, H), "#1a2f1a")

        rgb_img     = Image.new("RGB", img.size, (0, 0, 0))
        rgb_img.paste(img, mask=img.split()[3])
        self._bg_tk = ImageTk.PhotoImage(rgb_img)
        self._canvas.delete("all")
        self._canvas.create_image(0, 0, anchor="nw",
                                  image=self._bg_tk, tags=("bg",))

    # ------------------------------------------------------------------
    def _start_round(self, r):
        self._round_clearing = False   # permite detectar el fin de la nueva ronda
        self._rounds.start_round(r)
        cfg = self._rounds.config
        self._banner.show(
            cfg.get("title", f"RONDA {r}"),
            cfg.get("subtitle", ""),
            duration=2.2,
            on_done=lambda: sounds.play_round_start(),
        )
        sounds.play_round_start()

    # ------------------------------------------------------------------
    def _tick(self):
        if self._state != "playing":
            return

        # Delta tiempo real (max 50 ms para evitar saltos grandes)
        now = time.perf_counter()
        dt  = min(now - self._t0, 0.05)
        self._t0 = now

        self._update(dt)
        self._draw()

        self.after(int(1000 / FPS), self._tick)

    # ------------------------------------------------------------------
    def _update(self, dt):
        frame_rgb, attacking, hx, hy, _ = self._detector.get_snapshot()

        player  = self._player
        enemies = self._enemies

        # Temporizador de combo
        self._combo_timer = max(0.0, self._combo_timer - dt)
        if self._combo_timer <= 0.0:
            self._combo = 1

        player.update(attacking, hx, hy, dt)
        self._banner.update(dt)

        # Spawn de enemigos
        if self._rounds.should_spawn(dt):
            cfg  = self._rounds.config
            side = random.choice(["left", "right"])
            ex   = 50 if side == "left" else W - 50
            fr   = side == "right"
            enemies.append(WizardEnemy(
                x=ex,
                facing_right=fr,
                hp=cfg.get("hp", 1),
                speed=cfg.get("speed", 2.0),
                atk_cd=cfg.get("atk_cd", 2.5),
            ))
            self._rounds.pop_spawn()

        # Actualizar enemigos y colisiones
        px, py = player.x, player.y
        atk_cx, atk_cy, atk_r = player.attack_box()

        for en in enemies:
            en.update(px, py, dt)

            # Colision enemigo golpea al jugador
            if en.just_attacked:
                ex0, ex1, ey0, ey1 = en.hitbox()
                if (ex0 <= px <= ex1) and (ey0 <= py <= ey1):
                    player.take_hit()
                    self._shake()

            # Jugador golpea al enemigo
            if player.is_attacking and en.alive:
                ex0, ex1, ey0, ey1 = en.hitbox()
                ecx = (ex0 + ex1) / 2
                ecy = (ey0 + ey1) / 2
                dist = math.hypot(atk_cx - ecx, atk_cy - ecy)
                if dist < atk_r:
                    en.take_hit()
                    if not en.alive:
                        # Sistema de combo (ventana de 2 s entre kills)
                        if self._combo_timer > 0.0:
                            self._combo = min(self._combo + 1, 8)
                        else:
                            self._combo = 1
                        self._combo_timer = 2.0
                        player.score += SCORE_KILL * self._combo
                        sounds.play_enemy_die()
                        for _ in range(8):
                            self._particles.append(
                                Particle(ecx, ecy, C_GOLD))

        # Limpiar enemigos muertos
        self._enemies = [e for e in enemies if e.alive]

        # Particulas
        for p in self._particles:
            p.update(dt)
        self._particles = [p for p in self._particles if not p.dead]

        # Muerte del jugador
        if player.dead:
            self._state = "idle"
            self._round_clearing = True   # bloquea logica de rondas
            sounds.play_game_over()
            self.after(1200, lambda: self._on_game_over(player.score))
            return

        # Fin de ronda / victoria  (solo se ejecuta UNA vez por transicion)
        if self._rounds.round_clear(len(self._enemies)) and not self._round_clearing:
            self._round_clearing = True   # bloqueo: impide re-entrar cada tick
            if self._rounds.is_last_round:
                self._state = "idle"
                player.score += SCORE_ROUND_BONUS * 2
                sounds.play_victory()
                self.after(1000, lambda: self._on_victory(player.score))
            else:
                next_r = self._rounds.round_num + 1
                player.score += SCORE_ROUND_BONUS
                sounds.play_round_complete()
                self._banner.show(
                    "RONDA COMPLETADA!",
                    f"+{SCORE_ROUND_BONUS} PUNTOS",
                    duration=2.0,
                    on_done=lambda: self._start_round(next_r),
                )

    # ------------------------------------------------------------------
    def _draw(self):
        c = self._canvas

        # Eliminar solo los items dinamicos (el fondo "bg" permanece)
        c.delete("game")
        c.delete("hud")
        c.delete("banner")

        # Entidades de juego
        for en in self._enemies:
            en.draw(c)
        for p in self._particles:
            p.draw(c)
        self._player.draw(c)

        # Banner encima de todo
        self._banner.draw()

        # Combo indicator
        if self._combo > 1:
            c.create_text(
                W // 2, 58,
                text=f"x{self._combo} COMBO!",
                font=("Consolas", 22, "bold"),
                fill=C_ORANGE, anchor="center", tags=("hud",),
            )

        # HUD (siempre al frente gracias al orden de dibujado)
        frame_rgb, _, _, _, _ = self._detector.get_snapshot()
        self._hud.draw(
            hp             = self._player.hp,
            score          = self._player.score,
            round_num      = self._rounds.round_num,
            enemies_alive  = len(self._enemies),
            enemies_pending= self._rounds.enemies_pending,
            frame_rgb      = frame_rgb,
        )

    # ------------------------------------------------------------------
    def _shake(self):
        """Pequenio efecto de sacudida de pantalla al recibir danio."""
        ox, oy = 0, 0
        for dx, dy, delay in [(6, 0, 0), (-6, 0, 40), (0, 4, 80), (0, 0, 120)]:
            self.after(delay, lambda x=dx, y=dy: self._canvas.place(x=x, y=y))
        self.after(160, lambda: self._canvas.place(x=0, y=0))
