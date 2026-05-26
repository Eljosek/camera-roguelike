"""
main.py - Punto de entrada del juego.

Uso:
    cd Juego_Proyecto_Final_Rondas
    python main.py

Requiere:
    pip install pillow opencv-python mediapipe
"""

import sys
import os

# Asegura que los imports de 'src.*' funcionen desde cualquier directorio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk

from src.utils import W, H
from src.hand_tracking import CameraDetector
from src.menu import SplashScreen, MenuScreen, HowToPlayScreen, VictoryScreen
from src.game import GameScreen


class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Infierno de Magos  |  Proyecto Final CG 2026-1")
        self.geometry(f"{W}x{H}")
        self.resizable(True, True)
        self.configure(bg="#0a1a0e")

        # Pantalla completa con F11  /  salir con Escape
        self._fullscreen = False
        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<Escape>", self._exit_fullscreen)

        # Detector de camara: empieza en hilo de fondo
        self._detector   = CameraDetector()
        self._detector.start()

        self._current = None
        self._to_splash()

    # ------------------------------------------------------------------
    # Gestion de pantallas
    # ------------------------------------------------------------------

    def _switch(self, frame: tk.Frame):
        if self._current is not None:
            self._current.destroy()
        self._current = frame
        frame.pack(fill="both", expand=True)

    def _to_splash(self):
        self._switch(SplashScreen(self, on_done=self._to_menu))

    def _to_menu(self):
        self._switch(MenuScreen(
            self,
            on_play=self._start_game,
            on_how=self._to_howto,
            on_quit=self._quit,
        ))

    def _to_howto(self):
        self._switch(HowToPlayScreen(self, on_back=self._to_menu))

    def _start_game(self):
        screen = GameScreen(
            self,
            detector=self._detector,
            on_game_over=self._on_game_over,
            on_victory=self._on_victory,
        )
        self._switch(screen)
        screen.start()

    def _on_game_over(self, score: int = 0):
        self._switch(VictoryScreen(
            self,
            score=score,
            on_menu=self._to_menu,
            won=False,
        ))

    def _on_victory(self, score: int):
        self._switch(VictoryScreen(
            self,
            score=score,
            on_menu=self._to_menu,
            won=True,
        ))

    def _quit(self):
        self._cleanup()
        self.destroy()

    # ------------------------------------------------------------------
    # Pantalla completa
    # ------------------------------------------------------------------

    def _toggle_fullscreen(self, event=None):
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)

    def _exit_fullscreen(self, event=None):
        if self._fullscreen:
            self._fullscreen = False
            self.attributes("-fullscreen", False)

    # ------------------------------------------------------------------
    def _cleanup(self):
        try:
            self._detector.stop()
        except Exception:
            pass

    def on_closing(self):
        self._cleanup()
        self.destroy()


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
