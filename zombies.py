import pygame
import math
import random
from constants import *
from ui import draw_health_bar

class Zombie:
    def __init__(self, x, y, row, animation_time):
        self.x = x
        self.y = y
        self.row = row
        self.health = 200
        self.max_health = 200
        self.speed = 0.3
        self.damage = 20
        self.armor = 0
        self.max_armor = 0
        
        self.is_attacking = False
        self.attacking_plant = None
        self.attack_cooldown = 0
        
        self.start_time = animation_time
        self.walk_frame = 0
        self.animation_offset = 0
        
        self.is_slowed = False
        self.slow_timer = 0
        self.slow_duration = 3000
        
        self.death_shake = 0
    
    def apply_slow(self):
        self.is_slowed = True
        self.slow_timer = self.slow_duration
    
    def update(self, animation_time):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.is_slowed:
            self.slow_timer -= 16
            if self.slow_timer <= 0:
                self.is_slowed = False
        
        current_speed = self.speed * 0.5 if self.is_slowed else self.speed
        
        if not self.is_attacking:
            self.x -= current_speed
            self.walk_frame += 0.05
            self.animation_offset = math.sin(self.walk_frame * 3) * 5
        else:
            self.walk_frame += 0.02
            self.animation_offset = math.sin(self.walk_frame * 2) * 2
    
    def take_damage(self, damage):
        if self.armor > 0:
            armor_damage = min(damage, self.armor)
            self.armor -= armor_damage
            damage -= armor_damage
        self.health -= damage
    
    def draw(self, surface, animation_time):
        pass
    
    def _draw_body_base(self, surface, center_x, center_y, elapsed):
        body_color = (80, 80, 120) if self.is_slowed else (120, 120, 100)
        outline_color = (60, 60, 80) if self.is_slowed else (80, 80, 60)
        
        pygame.draw.ellipse(surface, body_color, 
                           (center_x - 15, center_y - 20, 30, 45))
        pygame.draw.ellipse(surface, outline_color, 
                           (center_x - 15, center_y - 20, 30, 45), 2)
        
        arm_swing = math.sin(self.walk_frame * 3) * 15
        arm_color = (70, 70, 100) if self.is_slowed else (100, 100, 80)
        
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 25, center_y - 10 + arm_swing, 12, 25))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x + 13, center_y - 10 - arm_swing, 12, 25))
        
        leg_swing = math.sin(self.walk_frame * 2) * 10
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 10, center_y + 20 + leg_swing, 10, 20))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x, center_y + 20 - leg_swing, 10, 20))
    
    def _draw_head_base(self, surface, center_x, center_y, elapsed):
        head_color = (180, 180, 150) if self.is_slowed else (200, 180, 160)
        head_outline = (140, 140, 100) if self.is_slowed else (160, 140, 120)
        
        pygame.draw.ellipse(surface, head_color,
                           (center_x - 12, center_y - 50, 24, 28))
        pygame.draw.ellipse(surface, head_outline,
                           (center_x - 12, center_y - 50, 24, 28), 2)
        
        eye_offset = math.sin(elapsed * 0.002) * 1
        
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x - 8 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 7 + eye_offset, center_y - 44, 3, 4))
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x + 3 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 4 + eye_offset, center_y - 44, 3, 4))
        
        if self.is_attacking:
            mouth_angle = math.sin(elapsed * 0.01) * 0.5
            pygame.draw.arc(surface, BROWN,
                           (center_x - 8, center_y - 32, 16, 12),
                           0, 3.14, 3)
            pygame.draw.rect(surface, BROWN,
                           (center_x - 6, center_y - 28, 12, 4))
        else:
            pygame.draw.arc(surface, BROWN,
                           (center_x - 6, center_y - 35, 12, 10),
                           0, 3.14, 2)

class NormalZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.3
        self.damage = 20
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        pygame.draw.polygon(surface, (50, 50, 70) if self.is_slowed else (70, 70, 50),
                           [(center_x - 15, center_y - 50),
                            (center_x, center_y - 70),
                            (center_x + 15, center_y - 50)])
        
        if self.is_slowed:
            frost_surface = pygame.Surface((50, 100), pygame.SRCALPHA)
            frost_surface.fill((0, 150, 255, 30))
            surface.blit(frost_surface, (center_x - 25, center_y - 50))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class ConeZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.armor = 170
        self.max_armor = 170
        self.speed = 0.3
        self.damage = 20
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        if self.armor > 0:
            cone_color = ORANGE
            cone_outline = (200, 100, 0)
            if self.armor < self.max_armor * 0.3:
                cone_color = (150, 100, 0)
            
            pygame.draw.polygon(surface, cone_color,
                               [(center_x - 12, center_y - 45),
                                (center_x, center_y - 85),
                                (center_x + 12, center_y - 45)])
            pygame.draw.polygon(surface, cone_outline,
                               [(center_x - 12, center_y - 45),
                                (center_x, center_y - 85),
                                (center_x + 12, center_y - 45)], 2)
            
            pygame.draw.ellipse(surface, cone_outline,
                               (center_x - 14, center_y - 48, 28, 8))
            
            if self.armor < self.max_armor * 0.5:
                crack_color = (100, 50, 0)
                pygame.draw.line(surface, crack_color,
                               (center_x - 5, center_y - 55),
                               (center_x + 5, center_y - 70), 2)
        
        if self.is_slowed:
            frost_surface = pygame.Surface((50, 120), pygame.SRCALPHA)
            frost_surface.fill((0, 150, 255, 30))
            surface.blit(frost_surface, (center_x - 25, center_y - 70))
        
        draw_health_bar(surface, self.x, self.y - 90, self.health, self.max_health)
        
        if self.max_armor > 0:
            draw_health_bar(surface, self.x, self.y - 100, self.armor, self.max_armor, width=30, height=4)

class BucketZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.armor = 450
        self.max_armor = 450
        self.speed = 0.3
        self.damage = 20
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        if self.armor > 0:
            bucket_color = GRAY
            bucket_highlight = LIGHT_GRAY
            if self.armor < self.max_armor * 0.3:
                bucket_color = DARK_GRAY
            
            pygame.draw.ellipse(surface, bucket_color,
                               (center_x - 18, center_y - 48, 36, 12))
            
            pygame.draw.rect(surface, bucket_color,
                            (center_x - 15, center_y - 78, 30, 32))
            
            pygame.draw.polygon(surface, bucket_color,
                               [(center_x - 15, center_y - 78),
                                (center_x - 12, center_y - 46),
                                (center_x + 15, center_y - 78)])
            pygame.draw.polygon(surface, bucket_color,
                               [(center_x + 15, center_y - 78),
                                (center_x + 12, center_y - 46),
                                (center_x - 15, center_y - 78)])
            
            pygame.draw.ellipse(surface, bucket_highlight,
                               (center_x - 8, center_y - 75, 8, 20))
            
            pygame.draw.ellipse(surface, DARK_GRAY,
                               (center_x - 18, center_y - 48, 36, 12), 2)
            
            if self.armor < self.max_armor * 0.5:
                crack_color = (40, 40, 40)
                pygame.draw.line(surface, crack_color,
                               (center_x - 8, center_y - 60),
                               (center_x + 5, center_y - 75), 2)
                pygame.draw.line(surface, crack_color,
                               (center_x + 3, center_y - 50),
                               (center_x - 3, center_y - 68), 2)
        
        if self.is_slowed:
            frost_surface = pygame.Surface((60, 130), pygame.SRCALPHA)
            frost_surface.fill((0, 150, 255, 30))
            surface.blit(frost_surface, (center_x - 30, center_y - 70))
        
        draw_health_bar(surface, self.x, self.y - 95, self.health, self.max_health)
        
        if self.max_armor > 0:
            draw_health_bar(surface, self.x, self.y - 105, self.armor, self.max_armor, width=30, height=4)
