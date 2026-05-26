"""
hand_tracking.py - Deteccion de manos con MediaPipe Hands (SOLO MediaPipe).

Autor:  Jose Miguel Herrera Gutierrez
Curso:  Computacion Grafica - Proyecto Final 2026-1  |  UTP

NO usa deteccion por color de piel ni contornos OpenCV.
Eso causaba falsos positivos en la cara y el fondo.

La camara muestra el esqueleto completo de los 21 landmarks de la mano,
igual que los scripts populares de MediaPipe (puntos + conexiones entre ellos).

Modo UNA MANO:
  - Mano abierta  (>= 2 dedos extendidos) -> mueve el personaje
  - Puno cerrado  (<= 1 dedo extendido)   -> self.attacking = True

Coordenadas en espacio de pantalla: hand_x en [0, W], hand_y en [0, H].
Posicion basada en el centroide de la palma (puntos 0, 1, 5, 9, 13, 17)
para mayor estabilidad que usar todos los 21 landmarks.
"""

import os
import threading
import time
from collections import Counter, deque

import cv2
import numpy as np

from src.utils import CAM_W, CAM_H, W, H

# ---------------------------------------------------------------------------
# MediaPipe Tasks API — compatible con Python 3.12+
# En Python 3.14, mp.solutions NO existe; solo mp.tasks esta disponible.
# ---------------------------------------------------------------------------
import urllib.request

MEDIAPIPE_OK    = False
_mp             = None
_HandLandmarker = None
_BaseOptions    = None
_mp_vision      = None

# Modelo de deteccion de manos (se descarga automaticamente, ~8 MB)
_MODEL_FILENAME = "hand_landmarker.task"
_MODEL_PATH     = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               _MODEL_FILENAME)
_MODEL_URL      = ("https://storage.googleapis.com/mediapipe-models/"
                   "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")

# Conexiones del esqueleto (21 puntos) — mismo grafo que mp.solutions.hands
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20),
]

try:
    import mediapipe as mp
    from mediapipe.tasks import python as _mp_python
    from mediapipe.tasks.python import vision as _mp_vision_mod
    _mp             = mp
    _HandLandmarker = _mp_vision_mod.HandLandmarker
    _BaseOptions    = _mp_python.BaseOptions
    _mp_vision      = _mp_vision_mod
    MEDIAPIPE_OK    = True
    print("[hand_tracking] MediaPipe Tasks API cargado correctamente ✓")
except ImportError as e:
    print(f"[hand_tracking] ERROR importando mediapipe: {e}")
    print("[hand_tracking] Ejecuta: pip install mediapipe")
except Exception as e:
    print(f"[hand_tracking] ERROR configurando MediaPipe: {e}")


def _ensure_model() -> bool:
    """Descarga el modelo .task si no existe localmente. Retorna True si OK."""
    if os.path.exists(_MODEL_PATH):
        return True
    try:
        print("[hand_tracking] Descargando modelo MediaPipe (~8 MB) — espera...")
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        print(f"[hand_tracking] Modelo guardado en: {_MODEL_PATH} ✓")
        return True
    except Exception as e:
        print(f"[hand_tracking] ERROR descargando modelo: {e}")
        if os.path.exists(_MODEL_PATH):      # borrar archivo incompleto
            os.remove(_MODEL_PATH)
        return False


# Landmarks de los 4 dedos (no el pulgar)
FINGER_TIPS = [8, 12, 16, 20]   # puntas: indice, medio, anular, menique
FINGER_MCPS = [5,  9, 13, 17]   # MCP:    nudillos base de cada dedo

# Puntos de la palma para calcular el centroide (mas estable que los 21)
PALM_IDS = [0, 1, 5, 9, 13, 17]


class CameraDetector:
    """
    Hilo de fondo que captura la webcam y detecta UNA mano con MediaPipe.

    API publica:
        detector.start()         -> inicia el hilo
        detector.stop()          -> detiene el hilo
        detector.get_snapshot()  -> (frame_rgb, attacking, hand_x, hand_y, debug)

    Coordenadas en espacio de pantalla: hand_x en [0, W], hand_y en [0, H].
    """

    def __init__(self):
        self.frame_rgb  = None
        self.attacking  = False
        self.hand_x     = W / 2
        self.hand_y     = H / 2
        self.hand_found = False
        self.debug_info = {"backend": "Iniciando...", "status": "Esperando camara"}

        self._lock    = threading.Lock()
        self._running = False
        self._thread  = None

        # Suavizado de posicion (5 muestras: balance suavidad / latencia)
        self._x_hist   = deque(maxlen=5)
        self._y_hist   = deque(maxlen=5)
        # Suavizado de ataque (5 muestras para evitar parpadeo)
        self._atk_hist = deque(maxlen=5)

    # ------------------------------------------------------------------
    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)

    def get_snapshot(self):
        """Retorna (frame_rgb, attacking, hand_x, hand_y, debug_info)."""
        with self._lock:
            frame = self.frame_rgb.copy() if self.frame_rgb is not None else None
            return (frame, self.attacking, self.hand_x,
                    self.hand_y, dict(self.debug_info))

    # ------------------------------------------------------------------
    def _loop(self):
        cap      = None
        detector = None
        try:
            cap = (cv2.VideoCapture(0, cv2.CAP_DSHOW)
                   if os.name == "nt" else cv2.VideoCapture(0))
            if not cap.isOpened():
                cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                with self._lock:
                    self.debug_info = {
                        "backend": "Sin camara",
                        "status":  "No se pudo abrir la webcam",
                    }
                return

            cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS,          30)
            try:
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            except Exception:
                pass

            if not MEDIAPIPE_OK:
                self._loop_no_mediapipe(cap)
                return

            # Descargar modelo si es la primera ejecucion (~8 MB, una sola vez)
            if not _ensure_model():
                self._loop_no_mediapipe(cap)
                return

            # Crear detector con la Tasks API (nueva API, Python 3.14 compatible)
            opts     = _mp_vision.HandLandmarkerOptions(
                base_options=_BaseOptions(model_asset_path=_MODEL_PATH),
                num_hands=1,
                min_hand_detection_confidence=0.70,
                min_hand_presence_confidence=0.60,
                min_tracking_confidence=0.60,
            )
            detector = _HandLandmarker.create_from_options(opts)

            while self._running:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.033)
                    continue

                frame = cv2.flip(frame, 1)   # espejo horizontal

                atk, hx, hy, found, debug, annotated = self._process(frame, detector)

                self._atk_hist.append(atk)
                atk_stable = Counter(self._atk_hist).most_common(1)[0][0]

                # Redimensionar para la ventana del juego
                cam_display = cv2.resize(annotated, (CAM_W, CAM_H),
                                         interpolation=cv2.INTER_AREA)

                # Barra de estado en la parte inferior
                estado = "ATAQUE" if atk_stable else ("MANO OK" if found else "SIN MANO")
                col_st = (60, 60, 255) if atk_stable else (
                          (60, 230, 60) if found else (160, 160, 160))
                cv2.rectangle(cam_display,
                              (0, CAM_H - 18), (CAM_W, CAM_H),
                              (0, 0, 0), -1)
                cv2.putText(cam_display, estado, (4, CAM_H - 4),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                            col_st, 1, cv2.LINE_AA)

                with self._lock:
                    self.frame_rgb  = cv2.cvtColor(cam_display, cv2.COLOR_BGR2RGB)
                    self.attacking  = atk_stable
                    self.hand_x     = hx
                    self.hand_y     = hy
                    self.hand_found = found
                    self.debug_info = debug
        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
            if detector is not None:
                try:
                    detector.close()
                except Exception:
                    pass

    # ------------------------------------------------------------------
    def _process(self, frame, detector):
        """
        Detecta la mano con MediaPipe Tasks API, dibuja el esqueleto manual
        (21 landmarks + conexiones) y retorna coordenadas en espacio pantalla.
        """
        h_f, w_f = frame.shape[:2]

        # Convertir a RGB y crear mp.Image para la Tasks API
        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb      = np.ascontiguousarray(rgb)   # garantizar memoria contigua
        mp_image = _mp.Image(image_format=_mp.ImageFormat.SRGB, data=rgb)
        results  = detector.detect(mp_image)

        annotated = frame.copy()
        hx, hy = W / 2, H / 2
        atk    = False
        found  = False

        if results.hand_landmarks:
            lm = results.hand_landmarks[0]   # lista de NormalizedLandmark

            # ---- Esqueleto manual (conexiones + puntos) ----
            pts = [(int(l.x * w_f), int(l.y * h_f)) for l in lm]
            for a, b in HAND_CONNECTIONS:
                cv2.line(annotated, pts[a], pts[b], (0, 200, 80), 2, cv2.LINE_AA)
            for i, (px, py) in enumerate(pts):
                r = 6 if i in FINGER_TIPS else 4
                cv2.circle(annotated, (px, py), r, (255, 255, 255), -1)
                cv2.circle(annotated, (px, py), r + 1, (0, 130, 50), 1)

            # ---- Centroide de la palma (puntos 0,1,5,9,13,17) ----
            palm_x = sum(lm[i].x for i in PALM_IDS) / len(PALM_IDS)
            palm_y = sum(lm[i].y for i in PALM_IDS) / len(PALM_IDS)
            hx, hy = self._smooth_pt(palm_x * W, palm_y * H)
            found  = True

            # ---- Deteccion de puno cerrado ----
            extended = sum(
                1 for tip, mcp in zip(FINGER_TIPS, FINGER_MCPS)
                if lm[tip].y < lm[mcp].y
            )
            thumb_ext  = abs(lm[4].x - lm[5].x) > 0.06
            total_ext  = extended + (1 if thumb_ext else 0)
            atk = total_ext <= 1

            # ---- Etiqueta sobre la muneca ----
            wx  = int(lm[0].x * w_f)
            wy  = max(30, int(lm[0].y * h_f) - 15)
            txt = "ATAQUE" if atk else "ABIERTA"
            col = (60, 60, 255) if atk else (60, 230, 60)

            (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
            tx0 = max(0, wx - tw // 2)
            cv2.rectangle(annotated,
                           (tx0 - 3, wy - th - 3), (tx0 + tw + 3, wy + 3),
                           (0, 0, 0), -1)
            cv2.putText(annotated, txt, (tx0, wy),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, col, 2, cv2.LINE_AA)

            # Punto en el centroide de la palma
            px_c = int(palm_x * w_f)
            py_c = int(palm_y * h_f)
            cv2.circle(annotated, (px_c, py_c), 8, (0, 255, 120), -1)
            cv2.circle(annotated, (px_c, py_c), 10, (255, 255, 255), 1)

        else:
            self._clear_smooth()
            cv2.putText(annotated, "Muestra tu mano", (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75,
                        (200, 200, 200), 2, cv2.LINE_AA)

        debug = {
            "backend":   "MediaPipe Tasks",
            "status":    "Mano detectada" if found else "Muestra tu mano",
            "attacking": atk,
        }
        return atk, hx, hy, found, debug, annotated

    # ------------------------------------------------------------------
    def _loop_no_mediapipe(self, cap):
        """Bucle de emergencia cuando MediaPipe no esta instalado."""
        while self._running:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.05)
                continue
            frame = cv2.flip(frame, 1)
            msg = frame.copy()
            cv2.putText(msg, "INSTALA MEDIAPIPE:", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 60, 255), 2)
            cv2.putText(msg, "pip install mediapipe", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 60, 255), 2)
            cam_small = cv2.resize(msg, (CAM_W, CAM_H),
                                   interpolation=cv2.INTER_AREA)
            with self._lock:
                self.frame_rgb  = cv2.cvtColor(cam_small, cv2.COLOR_BGR2RGB)
                self.debug_info = {
                    "backend": "Sin MediaPipe",
                    "status":  "pip install mediapipe",
                }

    # ------------------------------------------------------------------
    def _smooth_pt(self, x, y):
        self._x_hist.append(x)
        self._y_hist.append(y)
        return float(np.mean(self._x_hist)), float(np.mean(self._y_hist))

    def _clear_smooth(self):
        self._x_hist.clear()
        self._y_hist.clear()

