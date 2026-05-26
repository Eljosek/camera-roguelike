"""
rounds.py - Configuracion de rondas y RoundManager.

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP
"""

# ---------------------------------------------------------------------------
# Datos de cada ronda
# ---------------------------------------------------------------------------

ROUND_DATA = {
    1: {
        "enemies":  3,
        "hp":       1,
        "speed":    1.8,
        "atk_cd":   2.8,
        "spawn_cd": 2.5,
        "title":    "RONDA 1",
        "subtitle": "El Despertar del Mago",
    },
    2: {
        "enemies":  5,
        "hp":       1,
        "speed":    2.2,
        "atk_cd":   2.4,
        "spawn_cd": 2.0,
        "title":    "RONDA 2",
        "subtitle": "La Horda se Aproxima",
    },
    3: {
        "enemies":  7,
        "hp":       2,
        "speed":    2.5,
        "atk_cd":   2.0,
        "spawn_cd": 1.8,
        "title":    "RONDA 3",
        "subtitle": "Magos Reforzados",
    },
    4: {
        "enemies":  9,
        "hp":       2,
        "speed":    3.0,
        "atk_cd":   1.6,
        "spawn_cd": 1.5,
        "title":    "RONDA 4",
        "subtitle": "El Ejercito Maldito",
    },
    5: {
        "enemies":  5,
        "hp":       5,
        "speed":    3.5,
        "atk_cd":   1.2,
        "spawn_cd": 3.0,
        "title":    "RONDA FINAL",
        "subtitle": "El Gran Mago Oscuro",
    },
}

MAX_ROUNDS   = 5
SCORE_KILL   = 100
SCORE_ROUND_BONUS = 500


# ---------------------------------------------------------------------------
# RoundManager
# ---------------------------------------------------------------------------

class RoundManager:
    """Gestiona el ciclo de rondas, el spawn de enemigos y el puntaje."""

    def __init__(self):
        self.round_num      = 0
        self._data          = {}
        self._pending       = 0
        self._spawn_timer   = 0.0

    # ------------------------------------------------------------------
    def start_round(self, r: int):
        self.round_num    = r
        self._data        = ROUND_DATA.get(r, {})
        self._pending     = self._data.get("enemies", 3)
        self._spawn_timer = 0.0

    @property
    def is_last_round(self) -> bool:
        return self.round_num >= MAX_ROUNDS

    @property
    def enemies_pending(self) -> int:
        return self._pending

    @property
    def config(self) -> dict:
        return self._data

    def round_clear(self, enemies_alive: int) -> bool:
        """True si no quedan enemigos activos ni pendientes de spawnear."""
        return self._pending == 0 and enemies_alive == 0

    def should_spawn(self, dt: float) -> bool:
        """Actualiza el temporizador de spawn y avisa si hay que spawnear."""
        if self._pending <= 0:
            return False
        self._spawn_timer -= dt
        if self._spawn_timer <= 0:
            self._spawn_timer = self._data.get("spawn_cd", 2.0)
            return True
        return False

    def pop_spawn(self):
        """Decrementa el contador de enemigos pendientes."""
        if self._pending > 0:
            self._pending -= 1
