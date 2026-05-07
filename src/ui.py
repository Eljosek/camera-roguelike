"""
UI - Interfaz de usuario
"""

import pygame
import numpy as np
from config import *

class UI:
    """Interfaz gráfica del juego"""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Fuentes
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        # Recursos
        self.show_debug = DEBUG_MODE
        self.frame_count = 0
        self.fps = 0
    
    def draw_hud(self, surface, player, level_manager):
        """Dibuja HUD (salud, nivel, score)"""
        
        # Barra de salud
        bar_width = 200
        bar_height = 20
        bar_x = 20
        bar_y = 20
        
        # Fondo
        pygame.draw.rect(surface, COLOR_RED, (bar_x, bar_y, bar_width, bar_height))
        
        # Salud actual
        health_ratio = player.health / player.max_health
        pygame.draw.rect(
            surface,
            COLOR_GREEN,
            (bar_x, bar_y, int(bar_width * health_ratio), bar_height)
        )
        
        # Borde
        pygame.draw.rect(surface, COLOR_WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Texto salud
        health_text = self.font_small.render(
            f"HP: {int(player.health)}/{int(player.max_health)}",
            True,
            COLOR_WHITE
        )
        surface.blit(health_text, (bar_x + bar_width + 10, bar_y))
        
        # Nivel
        level_text = self.font_small.render(
            f"Level: {player.level}",
            True,
            COLOR_CYAN
        )
        surface.blit(level_text, (bar_x, bar_y + 40))
        
        # Score
        score_text = self.font_small.render(
            f"Score: {player.score}",
            True,
            COLOR_YELLOW
        )
        surface.blit(score_text, (bar_x, bar_y + 70))
        
        # Enemigos restantes
        enemies_left = level_manager.level.get_remaining_enemies()
        enemies_text = self.font_small.render(
            f"Enemies: {enemies_left}",
            True,
            COLOR_WHITE
        )
        surface.blit(enemies_text, (self.screen_width - 250, 20))
        
        # Nivel actual
        current_level = self.font_small.render(
            f"Level: {level_manager.current_level}/{LEVEL_COUNT}",
            True,
            COLOR_WHITE
        )
        surface.blit(current_level, (self.screen_width - 250, 50))
        
        # Mostrar estado
        if player.defending:
            status_text = self.font_small.render("DEFENDING", True, COLOR_BLUE)
            surface.blit(status_text, (self.screen_width // 2 - 50, 20))
        
        if player.attacking:
            status_text = self.font_small.render("ATTACKING", True, COLOR_RED)
            surface.blit(status_text, (self.screen_width // 2 - 50, 20))
    
    def draw_game_over(self, surface, player, victory=False):
        """Dibuja pantalla de game over"""
        # Fondo semi-transparente
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill(COLOR_BLACK)
        surface.blit(overlay, (0, 0))
        
        # Texto
        if victory:
            title = self.font_large.render("VICTORY!", True, COLOR_GREEN)
        else:
            title = self.font_large.render("GAME OVER", True, COLOR_RED)
        
        score_text = self.font_medium.render(
            f"Final Score: {player.score}",
            True,
            COLOR_WHITE
        )
        
        level_text = self.font_medium.render(
            f"Level Reached: {player.level}",
            True,
            COLOR_WHITE
        )
        
        restart_text = self.font_small.render(
            "Press SPACE to restart or ESC to quit",
            True,
            COLOR_YELLOW
        )
        
        # Posicionar
        title_rect = title.get_rect(center=(self.screen_width // 2, 200))
        score_rect = score_text.get_rect(center=(self.screen_width // 2, 300))
        level_rect = level_text.get_rect(center=(self.screen_width // 2, 350))
        restart_rect = restart_text.get_rect(center=(self.screen_width // 2, 450))
        
        surface.blit(title, title_rect)
        surface.blit(score_text, score_rect)
        surface.blit(level_text, level_rect)
        surface.blit(restart_text, restart_rect)
    
    def draw_debug_info(self, surface, player, fps=0):
        """Dibuja información de debug"""
        if not self.show_debug:
            return
        
        debug_texts = [
            f"FPS: {fps}",
            f"Player Pos: ({int(player.rect.x)}, {int(player.rect.y)})",
            f"Health: {int(player.health)}/{int(player.max_health)}",
            f"Velocity: ({player.vx:.1f}, {player.vy:.1f})",
        ]
        
        for i, text in enumerate(debug_texts):
            debug_text = self.font_small.render(text, True, COLOR_GREEN)
            surface.blit(debug_text, (10, self.screen_height - 100 + i * 25))
    
    def draw_controls_hint(self, surface):
        """Dibuja pista de controles"""
        hints = [
            "Closed Fist = Attack",
            "Open Hand = Defend",
            "2 Fingers = Dodge",
        ]
        
        for i, hint in enumerate(hints):
            hint_text = self.font_small.render(hint, True, COLOR_YELLOW)
            surface.blit(hint_text, (self.screen_width - 300, self.screen_height - 100 + i * 25))
    
    def draw_camera_feed(self, surface, frame):
        """Dibuja el feed de camara en esquina inferior derecha"""
        if frame is None:
            return
        
        try:
            # Convertir frame BGR de OpenCV a RGB para pygame
            frame_rgb = frame[:, :, ::-1]  # BGR -> RGB
            frame_surface = pygame.surfarray.make_surface(
                np.rot90(frame_rgb)
            )
            # Escalar a tamano pequeno
            cam_w, cam_h = 180, 135
            frame_scaled = pygame.transform.scale(frame_surface, (cam_w, cam_h))
            
            # Posicion: esquina inferior derecha
            x = self.screen_width - cam_w - 10
            y = self.screen_height - cam_h - 10
            
            # Borde
            pygame.draw.rect(surface, COLOR_WHITE, (x - 2, y - 2, cam_w + 4, cam_h + 4), 2)
            surface.blit(frame_scaled, (x, y))
            
            # Etiqueta
            label = self.font_small.render("CAM", True, COLOR_WHITE)
            surface.blit(label, (x, y - 20))
        except Exception:
            pass  # Si falla silenciosamente, no romper el juego

    def update_fps(self, fps):
        """Actualiza FPS"""
        self.fps = fps
