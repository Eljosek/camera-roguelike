"""
Level - Gestión de niveles y generación procedimental
"""

import pygame
import random
import json
import os
from config import *
from enemy import Enemy, EnemySpawner

class Level:
    """Representa un nivel del juego"""
    
    def __init__(self, level_number=1):
        self.level_number = level_number
        self.is_boss_level = level_number in BOSS_LEVELS
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.tiles = pygame.sprite.Group()
        
        self.spawner = EnemySpawner(level_number)
        self.time_elapsed = 0
        self.wave = 0
        self.spawn_interval = 300  # frames
        
    def initialize(self, player):
        """Inicializa el nivel"""
        # Generar enemigos iniciales
        initial_count = ENEMIES_PER_LEVEL[min(self.level_number - 1, len(ENEMIES_PER_LEVEL) - 1)]
        for _ in range(initial_count):
            self._spawn_enemy()
        
        # Si es nivel jefe, generar jefe
        if self.is_boss_level:
            self._spawn_boss(player)
    
    def _spawn_enemy(self):
        """Genera un enemigo aleatorio"""
        x = random.randint(100, SCREEN_WIDTH - 100)
        y = random.randint(100, SCREEN_HEIGHT - 100)
        
        enemy_type = self._get_enemy_type()
        enemy = Enemy(x, y, enemy_type)
        self.enemies.add(enemy)
    
    def _spawn_boss(self, player):
        """Genera el jefe del nivel"""
        boss = Enemy(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, "boss")
        boss.health = boss.max_health * 3
        boss.speed = ENEMY_SPEED * 1.5
        self.enemies.add(boss)
    
    def _get_enemy_type(self):
        """Retorna tipo de enemigo según dificultad"""
        base_types = ["goblin", "orc"]
        
        if self.level_number >= 3:
            base_types.append("skeleton")
        if self.level_number >= 4:
            base_types.append("goblin")  # Más goblins
        
        return random.choice(base_types)
    
    def update(self, player):
        """Actualiza el estado del nivel"""
        self.time_elapsed += 1
        
        # Actualizar enemigos (usar lista para evitar modificar grupo durante iteracion)
        for enemy in list(self.enemies):
            enemy.update(player)
            
            # Remover muertos
            if not enemy.is_alive():
                enemy.kill()
                player.add_exp(50)  # Ganar XP
                player.score += 100
        
        # Spawning de oleadas
        if self.time_elapsed % self.spawn_interval == 0:
            if len(self.enemies) < 20:
                self._spawn_enemy()
    
    def check_collisions(self, player):
        """Verifica colisiones entre jugador y enemigos"""
        attack_area = player.get_attack_area()
        
        for enemy in list(self.enemies):
            # Dano al enemigo solo si el jugador esta atacando activamente
            if attack_area and attack_area.colliderect(enemy.rect) and player.attacking:
                enemy.take_damage(player.current_attack_damage)
            
            # Dano al jugador por contacto
            if player.rect.colliderect(enemy.rect):
                if enemy.attack_cooldown <= 0:
                    damage = enemy.attack()
                    if damage > 0:
                        player.take_damage(damage)
    
    def is_complete(self):
        """Revisa si el nivel está completado (todos enemigos derrotados)"""
        return len(self.enemies) == 0
    
    def get_remaining_enemies(self):
        """Retorna cantidad de enemigos restantes"""
        return len(self.enemies)


class LevelManager:
    """Gestiona la progresión de niveles"""
    
    def __init__(self):
        self.current_level = 1
        self.level = None
        self.completed_levels = 0
        self.game_over = False
    
    def start_level(self, player):
        """Inicia un nuevo nivel"""
        self.level = Level(self.current_level)
        self.level.initialize(player)
    
    def update(self, player):
        """Actualiza el nivel actual"""
        if self.level:
            self.level.update(player)
            self.level.check_collisions(player)
            
            # Avanzar al siguiente nivel
            if self.level.is_complete():
                self.next_level(player)
    
    def next_level(self, player):
        """Avanza al siguiente nivel"""
        self.completed_levels += 1
        self.current_level += 1
        
        if self.current_level > LEVEL_COUNT:
            self.game_over = True  # Victoria
        else:
            self.start_level(player)
    
    def draw(self, surface):
        """Dibuja el nivel"""
        surface.fill(COLOR_DARK_GRAY)
        
        # Dibujar enemigos
        for enemy in self.level.enemies:
            surface.blit(enemy.image, enemy.rect)
