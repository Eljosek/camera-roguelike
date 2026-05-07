"""
Player - Lógica del personaje jugable
"""

import pygame
import numpy as np
from config import *

class Player(pygame.sprite.Sprite):
    """Personaje controlado por gestos de cámara"""
    
    def __init__(self, x, y):
        super().__init__()
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        
        # Física
        self.vx = 0
        self.vy = 0
        self.speed = PLAYER_SPEED
        
        # Estado
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.attacking = False
        self.attack_cooldown = 0
        self.dodge_cooldown = 0
        self.defending = False
        self.current_attack_damage = 10
        
        # Inventario
        self.items = []
        self.score = 0
        self.level = 1
        self.exp = 0
        self.exp_next_level = 100
        
        # Visual
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill(COLOR_BLUE)
        self.draw_player()
        
    def draw_player(self):
        """Dibuja sprite del jugador (pixel art simple)"""
        self.image.fill(COLOR_BLUE)
        # Ojos
        pygame.draw.circle(self.image, COLOR_WHITE, (8, 8), 2)
        pygame.draw.circle(self.image, COLOR_WHITE, (24, 8), 2)
        # Boca
        pygame.draw.line(self.image, COLOR_WHITE, (10, 20), (22, 20), 2)
    
    def update(self, camera_x, camera_y, gesture, velocity=0):
        """Actualiza jugador basado en entrada de cámara"""
        
        # Movimiento suave hacia posición de cámara
        if camera_x is not None:
            target_x = camera_x
            target_y = camera_y
            
            # Interpolación suave
            self.vx = (target_x - self.rect.centerx) * 0.05
            self.vy = (target_y - self.rect.centery) * 0.05
        
        # Limitar velocidad máxima
        max_speed = self.speed
        self.vx = max(min(self.vx, max_speed), -max_speed)
        self.vy = max(min(self.vy, max_speed), -max_speed)
        
        # Aplicar movimiento
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        # Mantener en pantalla
        self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - PLAYER_SIZE))
        self.rect.y = max(0, min(self.rect.y, SCREEN_HEIGHT - PLAYER_SIZE))
        
        # Procesar gestos
        self._process_gesture(gesture, velocity)
        
        # Actualizar cooldowns
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            if self.attack_cooldown == 0:
                self.attacking = False
        if self.dodge_cooldown > 0:
            self.dodge_cooldown -= 1
    
    def _process_gesture(self, gesture, velocity):
        """Procesa gestos de entrada"""
        if gesture == "punch" and self.attack_cooldown <= 0:
            self.attack(velocity)
        elif gesture == "open_hand":
            self.defending = True
        else:
            self.defending = False
        
        if gesture == "dodge" and self.dodge_cooldown <= 0:
            self.dodge()
    
    def attack(self, velocity=0):
        """Realiza ataque"""
        self.attacking = True
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        # Mayor velocidad = mayor dano
        self.current_attack_damage = 10 + int(velocity * 50)
        return self.current_attack_damage
    
    def dodge(self):
        """Realiza dodge roll"""
        self.dodge_cooldown = 40
        # Dodge en dirección contraria al movimiento
        self.vx *= -3
        self.vy *= -3
    
    def take_damage(self, damage):
        """Recibe daño"""
        if self.defending:
            damage = int(damage * 0.5)  # Mitad de daño si defiende
        
        self.health -= damage
        return max(self.health, 0)
    
    def heal(self, amount):
        """Se cura"""
        self.health = min(self.health + amount, self.max_health)
    
    def add_exp(self, amount):
        """Gana experiencia"""
        self.exp += amount
        if self.exp >= self.exp_next_level:
            self.levelup()
    
    def levelup(self):
        """Sube de nivel"""
        self.level += 1
        self.exp = 0
        self.exp_next_level = int(self.exp_next_level * 1.5)
        self.max_health += 20
        self.health = self.max_health
        self.speed += 0.5
    
    def get_attack_area(self):
        """Retorna rect del área de ataque"""
        if self.attacking:
            return pygame.Rect(
                self.rect.centerx - PLAYER_ATTACK_RANGE // 2,
                self.rect.centery - PLAYER_ATTACK_RANGE // 2,
                PLAYER_ATTACK_RANGE,
                PLAYER_ATTACK_RANGE
            )
        return None
    
    def is_alive(self):
        """Revisa si está vivo"""
        return self.health > 0
