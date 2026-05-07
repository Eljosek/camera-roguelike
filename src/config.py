"""
Configuración global del proyecto
"""

# ==================== VENTANA ====================
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "Camera Roguelike - Hand Gesture Combat"

# ==================== CÁMARA ====================
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5

# ==================== JUGADOR ====================
PLAYER_SIZE = 32
PLAYER_SPEED = 5
PLAYER_MAX_HEALTH = 100
PLAYER_ATTACK_RANGE = 60
PLAYER_ATTACK_COOLDOWN = 30  # frames

# ==================== ENEMIGOS ====================
ENEMY_SIZE = 32
ENEMY_SPEED = 2
ENEMY_HEALTH = 20
ENEMY_DETECT_RANGE = 300
ENEMY_ATTACK_RANGE = 40
ENEMY_ATTACK_COOLDOWN = 60

# ==================== GESTOS ====================
GESTURE_PUNCH_THRESHOLD = 0.5
GESTURE_OPEN_HAND_THRESHOLD = 0.7
GESTURE_DODGE_THRESHOLD = 2  # dedos extendidos

# ==================== COLORES ====================
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_YELLOW = (255, 255, 0)
COLOR_CYAN = (0, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (32, 32, 32)

# ==================== NIVELES ====================
LEVEL_COUNT = 5
ENEMIES_PER_LEVEL = [5, 8, 10, 12, 15]
BOSS_LEVELS = [2, 4]  # Nivel 3 y 5 tienen jefe

# ==================== DEBUG ====================
DEBUG_MODE = False
SHOW_HAND_DETECTION = True
SHOW_COLLIDERS = False
SHOW_FPS = True
