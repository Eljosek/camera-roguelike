"""
Enemy - Lógica de enemigos
"""

import pygame
import random
from config import *

class Enemy(pygame.sprite.Sprite):
    """Enemigo básico con IA simple"""
    
    def __init__(self, x, y, enemy_type="goblin"):
        super().__init__()
        self.rect = pygame.Rect(x, y, ENEMY_SIZE, ENEMY_SIZE)
        self.enemy_type = enemy_type
        
        # Física
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-1, 1)
        self.speed = ENEMY_SPEED
        
        # Estado
        self.health = ENEMY_HEALTH
        self.max_health = ENEMY_HEALTH
        self.attack_cooldown = 0
        self.detecting_player = False
        
        # Visual
        self.image = pygame.Surface((ENEMY_SIZE, ENEMY_SIZE))
        self.color = self._get_color_by_type()
        self.image.fill(self.color)
        self.draw_enemy()
    
    def _get_color_by_type(self):
        """Retorna color según tipo"""
        colors = {
            "goblin": COLOR_GREEN,
            "orc": COLOR_RED,
            "skeleton": COLOR_GRAY,
            "boss": COLOR_YELLOW
        }
        return colors.get(self.enemy_type, COLOR_RED)
    
    def draw_enemy(self):
        """Dibuja sprite del enemigo"""
        self.image.fill(self.color)
        # Ojos malvados
        pygame.draw.circle(self.image, COLOR_WHITE, (8, 8), 2)
        pygame.draw.circle(self.image, COLOR_WHITE, (24, 8), 2)
        pygame.draw.circle(self.image, COLOR_BLACK, (8, 8), 1)
        pygame.draw.circle(self.image, COLOR_BLACK, (24, 8), 1)
    
    def update(self, player=None):
        """Actualiza lógica del enemigo"""
        
        # Detectar jugador
        if player:
            dist = self._distance_to(player)
            if dist < ENEMY_DETECT_RANGE:
                self.detecting_player = True
                self._move_toward(player)
            else:
                self.detecting_player = False
                self._wander()
        else:
            self._wander()
        
        # Aplicar movimiento
        self.rect.x += self.vx * self.speed
        self.rect.y += self.vy * self.speed
        
        # Mantener en pantalla
        self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - ENEMY_SIZE))
        self.rect.y = max(0, min(self.rect.y, SCREEN_HEIGHT - ENEMY_SIZE))
        
        # Actualizar cooldown
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
    
    def _distance_to(self, target):
        """Calcula distancia a un objetivo"""
        return ((self.rect.centerx - target.rect.centerx)**2 + 
                (self.rect.centery - target.rect.centery)**2)**0.5
    
    def _move_toward(self, target):
        """Se mueve hacia el objetivo"""
        dx = target.rect.centerx - self.rect.centerx
        dy = target.rect.centery - self.rect.centery
        dist = (dx**2 + dy**2)**0.5
        
        if dist > 0:
            self.vx = (dx / dist) * 0.5
            self.vy = (dy / dist) * 0.5
    
    def _wander(self):
        """Comportamiento de patrullaje"""
        # Cambiar dirección aleatoriamente
        if random.random() < 0.02:
            self.vx = random.uniform(-1, 1)
            self.vy = random.uniform(-1, 1)
    
    def take_damage(self, damage):
        """Recibe daño"""
        self.health -= damage
        return self.health
    
    def attack(self):
        """Intenta atacar, retorna dano causado (0 si en cooldown)"""
        if self.attack_cooldown <= 0:
            self.attack_cooldown = ENEMY_ATTACK_COOLDOWN
            return 10  # Dano base del enemigo
        return 0
    
    def get_attack_area(self):
        """Retorna área de ataque"""
        return pygame.Rect(
            self.rect.centerx - ENEMY_ATTACK_RANGE // 2,
            self.rect.centery - ENEMY_ATTACK_RANGE // 2,
            ENEMY_ATTACK_RANGE,
            ENEMY_ATTACK_RANGE
        )
    
    def is_alive(self):
        """Revisa si está vivo"""
        return self.health > 0


class EnemySpawner:
    """Genera enemigos proceduralmente"""
    
    def __init__(self, level=1):
        self.level = level
        self.enemy_count = ENEMIES_PER_LEVEL[min(level - 1, len(ENEMIES_PER_LEVEL) - 1)]
        self.enemies = pygame.sprite.Group()
    
    def spawn_enemies(self, count=None):
        """Genera enemigos al inicio del nivel"""
        if count is None:
            count = self.enemy_count
        
        for _ in range(count):
            x = random.randint(0, SCREEN_WIDTH - ENEMY_SIZE)
            y = random.randint(0, SCREEN_HEIGHT - ENEMY_SIZE)
            
            # Tipos según nivel
            enemy_type = self._get_enemy_type()
            enemy = Enemy(x, y, enemy_type)
            self.enemies.add(enemy)
    
    def _get_enemy_type(self):
        """Retorna tipo de enemigo según nivel"""
        types = ["goblin", "orc", "skeleton"]
        if self.level > 3:
            types.append("boss")
        return random.choice(types)
    
    def update(self, player):
        """Actualiza todos los enemigos"""
        for enemy in list(self.enemies):
            enemy.update(player)
            
            # Remover muertos
            if not enemy.is_alive():
                enemy.kill()
