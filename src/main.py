"""
Main - Punto de entrada y bucle principal del juego
"""

import pygame
import sys
import os

# Agregar src al path
sys.path.insert(0, os.path.dirname(__file__))

from config import *
from camera import CameraController
from player import Player
from level import LevelManager
from ui import UI

class Game:
    """Controlador principal del juego"""
    
    def __init__(self):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        
        # Sistemas
        self.camera = CameraController(CAMERA_WIDTH, CAMERA_HEIGHT, HAND_DETECTION_CONFIDENCE)
        self.ui = UI(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.level_manager = LevelManager()
        
        # Estado
        self.running = True
        self.game_active = True
        self.player = None
        self.last_frame = None
        
        self.init_game()
    
    def init_game(self):
        """Inicializa el juego"""
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.level_manager.start_level(self.player)
        self.game_active = True
    
    def handle_events(self):
        """Maneja eventos"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE and not self.game_active:
                    self.init_game()
                elif event.key == pygame.K_d:  # Debug toggle
                    self.ui.show_debug = not self.ui.show_debug
    
    def update(self):
        """Actualiza lógica del juego"""
        if not self.game_active:
            return
        
        # Obtener entrada de cámara
        x_norm, y_norm, frame, hand_landmarks = self.camera.get_hand_data()
        self.last_frame = frame  # guardar para dibujar
        
        # Mapear a coordenadas de juego
        camera_x, camera_y = self.camera.map_to_game_coords(
            x_norm, y_norm,
            SCREEN_WIDTH, SCREEN_HEIGHT
        )
        
        # Detectar gesto
        gesture = self.camera.detect_gesture(hand_landmarks)
        velocity = self.camera.get_velocity(x_norm, y_norm) if x_norm else 0
        
        # Actualizar jugador
        self.player.update(camera_x, camera_y, gesture, velocity)
        
        # Actualizar nivel
        self.level_manager.update(self.player)
        
        # Revisar si el jugador está vivo
        if not self.player.is_alive():
            self.game_active = False
        
        # Revisar victoria
        if self.level_manager.game_over:
            self.game_active = False
    
    def draw(self):
        """Renderiza la pantalla"""
        # Fondo
        self.screen.fill(COLOR_DARK_GRAY)
        
        # Dibujar nivel
        if self.game_active:
            self.level_manager.draw(self.screen)
            
            # Dibujar jugador
            self.screen.blit(self.player.image, self.player.rect)
            
            # Dibujar área de ataque (debug)
            if SHOW_COLLIDERS and self.player.attacking:
                attack_area = self.player.get_attack_area()
                pygame.draw.rect(self.screen, COLOR_RED, attack_area, 1)
            
            # HUD
            self.ui.draw_hud(self.screen, self.player, self.level_manager)
            
            # Debug info
            self.ui.draw_debug_info(self.screen, self.player, int(self.clock.get_fps()))
            
            # Camera feed overlay
            self.ui.draw_camera_feed(self.screen, self.last_frame)
            
            # Controles hint
            self.ui.draw_controls_hint(self.screen)
        
        # Game Over
        else:
            victory = self.level_manager.game_over
            self.ui.draw_game_over(self.screen, self.player, victory)
        
        pygame.display.flip()
    
    def run(self):
        """Bucle principal"""
        print("=" * 60)
        print("CAMERA ROGUELIKE - Starting Game")
        print("=" * 60)
        print()
        print("Controls:")
        print("  Closed Fist = Attack")
        print("  Open Hand = Defend")
        print("  2 Fingers = Dodge")
        print()
        print("Keys:")
        print("  D = Toggle Debug Info")
        print("  ESC = Quit")
        print()
        print("=" * 60)
        
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        self.shutdown()
    
    def shutdown(self):
        """Cierra el juego"""
        self.camera.release()
        pygame.quit()
        print("Game closed.")
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
