"""
menu.py - Pantallas de menu, instrucciones, victoria y derrota.

Autor:  Jose Miguel Herrera Gutierrez
Centro: Universidad Tecnologica De Pereira
Curso:  Computacion Grafica - Proyecto Final 2026-1
"""

import math
import os
import random
import tkinter as tk

from src.utils import W, H, C_BG, C_GOLD, C_WHITE, C_RED, C_GREEN, C_HUD_BG
from src import sounds

# ---- Fuentes ---------------------------------------------------------------
_F_TITLE  = ("Consolas", 52, "bold")
_F_LARGE  = ("Consolas", 28, "bold")
_F_MEDIUM = ("Consolas", 18, "bold")
_F_SMALL  = ("Consolas", 13)
_F_TINY   = ("Consolas", 11)

# Alias de retrocompatibilidad (usado internamente antes)
_FONT_TITLE  = _F_TITLE
_FONT_MEDIUM = _F_MEDIUM
_FONT_SMALL  = _F_SMALL
_FONT_TINY   = _F_TINY

# ---- Paleta extra ----------------------------------------------------------
_C_BTN   = "#0b1c0b"
_C_BTN_H = "#1c3c1c"
_C_GLOW  = "#fff5bb"
_C_DARK  = "#050e05"


# ---- High score ------------------------------------------------------------
def _hs_path():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "assets", "highscore.dat")

def _load_hs() -> int:
    try:
        with open(_hs_path()) as f:
            return int(f.read().strip())
    except Exception:
        return 0

def _save_hs(score: int):
    try:
        with open(_hs_path(), "w") as f:
            f.write(str(score))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# _Starfield  -  fondo animado con particulas flotantes
# ---------------------------------------------------------------------------
class _Starfield:
    """Crea N particulas flotantes animadas sobre un canvas Tkinter."""

    def __init__(self, canvas: tk.Canvas, count: int = 90):
        self._c    = canvas
        self._live = True
        self._data = []
        colors = ["#ffffff", C_GOLD, "#88bb88", "#aab8aa", "#cccccc"]
        for _ in range(count):
            x   = random.randint(0, W)
            y   = random.randint(0, H)
            r   = random.choice([1, 1, 1, 2])
            vx  = random.uniform(-0.5, 0.5)
            vy  = random.uniform(-0.25, 0.25)
            ph  = random.uniform(0, math.tau)
            col = random.choice(colors)
            oid = canvas.create_oval(x - r, y - r, x + r, y + r,
                                     fill=col, outline="", tags="star")
            self._data.append([oid, x, y, vx, vy, ph, r])
        self._step()

    def stop(self):
        self._live = False

    def _step(self):
        if not self._live:
            return
        try:
            c = self._c
            for s in self._data:
                oid, x, y, vx, vy, ph, r = s
                ph = (ph + 0.05) % math.tau
                x  = (x + vx) % W
                y  = (y + vy) % H
                rr = max(1, r + (1 if math.sin(ph) > 0.6 else 0))
                c.coords(oid, x - rr, y - rr, x + rr, y + rr)
                s[1], s[2], s[5] = x, y, ph
            c.after(40, self._step)
        except tk.TclError:
            self._live = False


# ---------------------------------------------------------------------------
# _glow  -  texto con efecto de brillo (shadow difuso + capa principal)
# ---------------------------------------------------------------------------
def _glow(canvas, x, y, text, font, fill=C_GOLD, shadow="#3a2000", **kw):
    """Dibuja texto con sombra dorada difusa y capa principal brillante."""
    for dx, dy in [(-3, 3), (3, 3), (-3, -3), (3, -3), (0, 3), (0, -3)]:
        canvas.create_text(x + dx, y + dy, text=text, font=font,
                           fill=shadow, anchor="center", **kw)
    canvas.create_text(x, y, text=text, font=font, fill=fill,
                       anchor="center", **kw)


# ---------------------------------------------------------------------------
# _cbtn  -  boton canvas con hover elegante
# ---------------------------------------------------------------------------
def _cbtn(canvas, x, y, w, h, text, command,
          fill=_C_BTN, hover=_C_BTN_H, outline=C_GOLD,
          font=("Consolas", 16, "bold"), fg=C_GOLD):
    """Crea un boton estilizado directamente en el canvas."""
    rid = canvas.create_rectangle(x - w // 2, y - h // 2,
                                   x + w // 2, y + h // 2,
                                   fill=fill, outline=outline,
                                   width=2, tags="btn")
    tid = canvas.create_text(x, y, text=text, font=font,
                              fill=fg, anchor="center", tags="btn")

    def _enter(_):
        canvas.itemconfig(rid, fill=hover, outline=_C_GLOW)
        canvas.itemconfig(tid, fill="#ffffff")
        canvas.config(cursor="hand2")

    def _leave(_):
        canvas.itemconfig(rid, fill=fill, outline=outline)
        canvas.itemconfig(tid, fill=fg)
        canvas.config(cursor="")

    def _click(_):
        sounds.play_menu_select()
        command()

    for item in (rid, tid):
        canvas.tag_bind(item, "<Enter>",    _enter)
        canvas.tag_bind(item, "<Leave>",    _leave)
        canvas.tag_bind(item, "<Button-1>", _click)

    return rid, tid


# ---------------------------------------------------------------------------
# SplashScreen  -  pantalla de inicio con creditos animados
# ---------------------------------------------------------------------------

class SplashScreen(tk.Frame):

    def __init__(self, master, on_done):
        super().__init__(master, bg=_C_DARK, width=W, height=H)
        self.pack_propagate(False)
        self._on_done = on_done

        canvas = tk.Canvas(self, width=W, height=H,
                           bg=_C_DARK, highlightthickness=0)
        canvas.pack()

        # Fondo animado
        self._sf = _Starfield(canvas, count=70)

        # Lineas decorativas
        for yi in [H // 3 - 20, H // 3 - 18, 2 * H // 3 + 18, 2 * H // 3 + 20]:
            canvas.create_line(80, yi, W - 80, yi,
                               fill="#2a2000" if (yi % 2 == 0) else C_GOLD,
                               width=1)

        # Titulo con glow
        _glow(canvas, W // 2, H // 2 - 140,
              "RONDAS DEL MAGO",
              ("Consolas", 54, "bold"),
              fill=C_GOLD, shadow="#4a3000")

        canvas.create_text(W // 2, H // 2 - 72,
                           text="Proyecto Final  -  Computacion Grafica",
                           font=_F_MEDIUM, fill=C_WHITE, anchor="center")

        # Separador
        canvas.create_line(W // 3, H // 2 - 38, 2 * W // 3, H // 2 - 38,
                           fill=C_GOLD, width=1)

        # Creditos
        creditos = [
            ("Jose Miguel Herrera Gutierrez",         ("Consolas", 18, "bold"), C_GOLD),
            ("Universidad Tecnologica De Pereira",    _F_SMALL,                 C_WHITE),
            ("Computacion Grafica  |  2026-1",        _F_TINY,                  "#888888"),
        ]
        cy = H // 2 + 8
        for txt, fnt, col in creditos:
            canvas.create_text(W // 2, cy, text=txt, font=fnt,
                               fill=col, anchor="center")
            cy += 34

        # Contador
        self._lbl = canvas.create_text(W // 2, H - 55,
                                       text="Iniciando en 3...",
                                       font=_F_SMALL, fill="#666666",
                                       anchor="center")
        self._canvas = canvas
        self._secs   = 3
        self._countdown()

    def _countdown(self):
        if self._secs <= 0:
            self._sf.stop()
            self._on_done()
            return
        self._canvas.itemconfig(self._lbl, text=f"Iniciando en {self._secs}...")
        self._secs -= 1
        self.after(1000, self._countdown)


# ---------------------------------------------------------------------------
# MenuScreen  -  menu principal con animacion
# ---------------------------------------------------------------------------

class MenuScreen(tk.Frame):

    def __init__(self, master, on_play, on_how, on_quit):
        super().__init__(master, bg=_C_DARK, width=W, height=H)
        self.pack_propagate(False)

        canvas = tk.Canvas(self, width=W, height=H,
                           bg=_C_DARK, highlightthickness=0)
        canvas.pack()

        # Fondo animado
        self._sf = _Starfield(canvas, count=100)

        # Barra superior decorativa
        canvas.create_rectangle(0, 0, W, 6, fill=C_GOLD, outline="")

        # Titulo con glow
        _glow(canvas, W // 2, 155,
              "RONDAS DEL MAGO",
              ("Consolas", 56, "bold"),
              fill=C_GOLD, shadow="#4a3000")

        canvas.create_text(W // 2, 220,
                           text="Controla al Guerrero con tu Camara",
                           font=_F_SMALL, fill="#aaaaaa", anchor="center")

        # Divisor
        for yi, col in [(248, "#2a2000"), (250, C_GOLD), (252, "#2a2000")]:
            canvas.create_line(W // 4, yi, 3 * W // 4, yi, fill=col, width=1)

        # Botones canvas centrados
        btn_w, btn_h, gap = 260, 48, 18
        by = H // 2 + 30
        _cbtn(canvas, W // 2, by - btn_h - gap, btn_w, btn_h,
              "  \u2694  JUGAR  \u2694", on_play)
        _cbtn(canvas, W // 2, by + btn_h // 2, btn_w, btn_h,
              "INSTRUCCIONES", on_how,
              outline="#66aa66", fg=C_GREEN)
        _cbtn(canvas, W // 2, by + btn_h * 2 + gap, btn_w, btn_h,
              "SALIR", on_quit,
              outline="#aa3333", fg=C_RED)

        # Pie
        canvas.create_rectangle(0, H - 32, W, H, fill="#050e05", outline="")
        canvas.create_text(
            W // 2, H - 14,
            text="Jose Miguel Herrera G.  |  UTP  |  2026-1  |  F11 = Pantalla completa",
            font=_F_TINY, fill="#444444", anchor="center")
        canvas.create_rectangle(0, H - 4, W, H, fill=C_GOLD, outline="")


# ---------------------------------------------------------------------------
# HowToPlayScreen  -  instrucciones del juego (corregidas para 1 sola mano)
# ---------------------------------------------------------------------------

class HowToPlayScreen(tk.Frame):

    def __init__(self, master, on_back):
        super().__init__(master, bg=_C_DARK, width=W, height=H)
        self.pack_propagate(False)

        canvas = tk.Canvas(self, width=W, height=H,
                           bg=_C_DARK, highlightthickness=0)
        canvas.pack()

        # Barras laterales decorativas
        canvas.create_rectangle(0, 0, 6, H, fill=C_GOLD, outline="")
        canvas.create_rectangle(W - 6, 0, W, H, fill=C_GOLD, outline="")

        # Titulo
        _glow(canvas, W // 2, 56, "COMO JUGAR", _F_LARGE)
        canvas.create_line(80, 85, W - 80, 85, fill=C_GOLD, width=1)

        # Tarjetas de instrucciones (1 sola mano: palma=mover, puno=atacar)
        cards = [
            (
                "\U0001f4f7  CAMARA",
                "Activa tu webcam al iniciar.\n"
                "Iluminacion frontal y fondo\n"
                "despejado mejoran la deteccion.",
                C_GREEN,
            ),
            (
                "\u270b  UNA MANO",
                "Coloca UNA mano frente\n"
                "a la camara. La posicion\n"
                "de tu palma mueve al guerrero.",
                C_GOLD,
            ),
            (
                "\u270a  ATAQUE",
                "Cierra el PUNO para atacar.\n"
                "El guerrero golpea cuando\n"
                "detecta el puno cerrado.",
                C_RED,
            ),
            (
                "\u2694  RONDAS",
                "Sobrevive 5 rondas de magos.\n"
                "Cada ronda es mas dificil.\n"
                "La ronda 5 tiene al jefe final.",
                "#80aaff",
            ),
        ]

        card_w  = 244
        card_h  = 160
        total_w = len(cards) * (card_w + 16) - 16
        sx      = (W - total_w) // 2 + card_w // 2
        cy_card = H // 2 - 10

        for i, (title, body, col) in enumerate(cards):
            cx = sx + i * (card_w + 16)
            # Sombra
            canvas.create_rectangle(cx - card_w // 2 + 4, cy_card - card_h // 2 + 4,
                                    cx + card_w // 2 + 4, cy_card + card_h // 2 + 4,
                                    fill="#050e05", outline="")
            # Card
            canvas.create_rectangle(cx - card_w // 2, cy_card - card_h // 2,
                                    cx + card_w // 2, cy_card + card_h // 2,
                                    fill="#0c1e0c", outline=col, width=2)
            # Cabecera
            canvas.create_rectangle(cx - card_w // 2, cy_card - card_h // 2,
                                    cx + card_w // 2, cy_card - card_h // 2 + 34,
                                    fill="#0d280d", outline="")
            canvas.create_text(cx, cy_card - card_h // 2 + 17,
                               text=title, font=("Consolas", 13, "bold"),
                               fill=col, anchor="center")
            canvas.create_text(cx, cy_card + 14,
                               text=body, font=_F_TINY,
                               fill="#dddddd", anchor="center", justify="center")

        # Controles de teclado
        kb_y = H - 95
        canvas.create_line(80, kb_y - 14, W - 80, kb_y - 14,
                           fill="#2a2000", width=1)
        canvas.create_text(W // 2, kb_y + 4,
                           text="\u2328  F11 = Pantalla completa    Escape = Salir de pantalla completa",
                           font=_F_TINY, fill="#888888", anchor="center")

        # Nota de fallback
        canvas.create_rectangle(80, H - 52, W - 80, H - 22,
                                 fill="#090f09", outline="#2a3a2a", width=1)
        canvas.create_text(W // 2, H - 37,
                           text="Sin camara = modo demostracion activo automaticamente",
                           font=_F_TINY, fill="#666666", anchor="center")

        _cbtn(canvas, W // 2, H - 12, 180, 28, "  VOLVER  ", on_back,
              font=("Consolas", 13, "bold"))


# ---------------------------------------------------------------------------
# VictoryScreen  -  victoria o derrota con puntaje animado y high score
# ---------------------------------------------------------------------------

class VictoryScreen(tk.Frame):

    def __init__(self, master, score: int, on_menu, won: bool = True):
        super().__init__(master, bg=_C_DARK, width=W, height=H)
        self.pack_propagate(False)

        hs  = _load_hs()
        new = score > hs
        if new:
            _save_hs(score)
            hs = score

        canvas = tk.Canvas(self, width=W, height=H,
                           bg=_C_DARK, highlightthickness=0)
        canvas.pack()

        # Fondo animado
        self._sf = _Starfield(canvas, count=110)

        bar_col = C_GOLD if won else C_RED
        canvas.create_rectangle(0, 0, W, 8, fill=bar_col, outline="")
        canvas.create_rectangle(0, H - 8, W, H, fill=bar_col, outline="")

        title  = "VICTORIA!" if won else "DERROTA"
        sub    = "Has derrotado a todos los magos" if won else "Los magos han ganado esta vez..."
        tc     = C_GOLD if won else C_RED
        shadow = "#4a3000" if won else "#4a0000"

        _glow(canvas, W // 2, 140, title, ("Consolas", 62, "bold"),
              fill=tc, shadow=shadow)

        canvas.create_text(W // 2, 212,
                           text=sub, font=_F_MEDIUM,
                           fill="#cccccc", anchor="center")

        canvas.create_line(W // 3, 240, 2 * W // 3, 240, fill=bar_col, width=1)

        # Puntaje animado (cuenta desde 0 hasta score)
        self._score_lbl = canvas.create_text(
            W // 2, 300,
            text="PUNTAJE:  0",
            font=("Consolas", 32, "bold"),
            fill=C_GOLD, anchor="center",
        )
        self._canvas    = canvas
        self._target    = score
        self._shown     = 0
        self._anim_score()

        # High score
        hs_text = "\u2605 NUEVO RECORD! \u2605" if new else f"Record:  {hs:,}"
        hs_col  = C_GREEN if new else "#888888"
        canvas.create_text(W // 2, 350, text=hs_text, font=_F_SMALL,
                           fill=hs_col, anchor="center")

        # Rango
        if   score >= 5000: rank, rc = "S", "#ffdd00"
        elif score >= 3000: rank, rc = "A", "#60ff60"
        elif score >= 1500: rank, rc = "B", "#60c0ff"
        else:               rank, rc = "C", "#888888"

        rank_names = {"S": "MAESTRO", "A": "EXPERTO", "B": "APRENDIZ", "C": "NOVATO"}
        canvas.create_rectangle(W // 2 - 90, 386, W // 2 + 90, 448,
                                fill="#0c1e0c", outline=rc, width=2)
        canvas.create_text(W // 2, 404, text="RANGO",
                           font=_F_TINY, fill="#888888", anchor="center")
        canvas.create_text(W // 2, 424,
                           text=f"{rank}  -  {rank_names[rank]}",
                           font=("Consolas", 14, "bold"), fill=rc,
                           anchor="center")

        _cbtn(canvas, W // 2, H - 70, 280, 50,
              "  MENU PRINCIPAL  ", on_menu,
              font=("Consolas", 17, "bold"))

    def _anim_score(self):
        """Anima el contador de puntaje de 0 al valor final."""
        if self._shown >= self._target:
            self._canvas.itemconfig(self._score_lbl,
                                     text=f"PUNTAJE:  {self._target:,}")
            return
        step = max(1, (self._target - self._shown) // 12)
        self._shown = min(self._shown + step, self._target)
        self._canvas.itemconfig(self._score_lbl,
                                 text=f"PUNTAJE:  {self._shown:,}")
        try:
            self.after(40, self._anim_score)
        except tk.TclError:
            pass
