"""
Camera Controller - Detección de mano y gestos con MediaPipe
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque

class CameraController:
    """Controla la captura de cámara y detección de gestos"""
    
    def __init__(self, width=640, height=480, confidence=0.7):
        self.width = width
        self.height = height
        self.confidence = confidence
        
        # MediaPipe
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=confidence,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Captura
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        # Suavizado de movimiento
        self.position_history = deque(maxlen=5)
        self.velocity_history = deque(maxlen=3)
        self.prev_x = 0
        self.prev_y = 0
        
    def get_hand_data(self):
        """
        Retorna: (x_norm, y_norm, frame, landmarks)
        Valores normalizados 0-1
        """
        ret, frame = self.cap.read()
        if not ret:
            return None, None, frame, None
        
        frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            # Usar centro de palma (landmark 9)
            palm = hand.landmark[9]
            x_norm = palm.x
            y_norm = palm.y
            
            # Suavizar con historial
            self.position_history.append((x_norm, y_norm))
            x_smooth = np.mean([p[0] for p in self.position_history])
            y_smooth = np.mean([p[1] for p in self.position_history])
            
            return x_smooth, y_smooth, frame, hand
        
        return None, None, frame, None
    
    def map_to_game_coords(self, x_norm, y_norm, game_width, game_height):
        """Convierte coordenadas normalizadas a coordenadas de juego"""
        if x_norm is None:
            return None, None
        
        # Espejo horizontal (cámara invierte)
        game_x = (1 - x_norm) * game_width
        game_y = y_norm * game_height
        
        return game_x, game_y
    
    def get_velocity(self, x_norm, y_norm):
        """Calcula velocidad de la mano"""
        if x_norm is None:
            return 0
        
        vel = np.sqrt((x_norm - self.prev_x)**2 + (y_norm - self.prev_y)**2)
        self.prev_x = x_norm
        self.prev_y = y_norm
        
        self.velocity_history.append(vel)
        return np.mean(self.velocity_history)
    
    def detect_gesture(self, hand_landmarks):
        """
        Detecta gestos de la mano
        Retorna: "punch", "open_hand", "dodge", "thumb_up", "none"
        """
        if hand_landmarks is None:
            return "none"
        
        hand = hand_landmarks
        
        def dist(p1, p2):
            return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
        
        # Cuenta dedos extendidos
        fingers_extended = 0
        
        # Pulgar (landmark 4 a la izquierda del punto 3)
        if hand.landmark[4].x < hand.landmark[3].x:
            fingers_extended += 1
            thumb_extended = True
        else:
            thumb_extended = False
        
        # Otros dedos (índice, medio, anular, meñique)
        for tip_idx in [8, 12, 16, 20]:
            if hand.landmark[tip_idx].y < hand.landmark[tip_idx - 2].y:
                fingers_extended += 1
        
        # Lógica de gestos
        if fingers_extended == 0:
            return "punch"  # Puño cerrado
        elif fingers_extended == 5:
            return "open_hand"  # Palma abierta
        elif fingers_extended == 2 and not thumb_extended:
            return "dodge"  # Dos dedos (V)
        elif thumb_extended and fingers_extended == 1:
            # Pulgar hacia arriba
            if hand.landmark[4].y < hand.landmark[3].y:
                return "thumb_up"
        
        return "none"
    
    def draw_hand_debug(self, frame):
        """Dibuja esqueleto de mano en el frame dado"""
        if frame is None:
            return frame
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand,
                    self.mp_hands.HAND_CONNECTIONS
                )
        
        return frame
    
    def release(self):
        """Libera recursos"""
        self.cap.release()
        self.hands.close()
