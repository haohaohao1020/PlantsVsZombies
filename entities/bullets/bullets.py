import pygame
import math
import random
from config import *

class Bullet:
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.speed = 6
        self.damage = 20
        self.is_projectile = False
        self.target_zombie = None
        self.start_x = x
        self.start_y = y
    
    def set_target(self, zombie):
        self.target_zombie = zombie
    
    def update(self):
        self.x += self.speed
    
    def draw(self, surface):
        pass

class PeaBullet(Bullet):
    def __init__(self, x, y, row):
        super().__init__(x, y, row)
        self.damage = 20
        self.rotation = 0
    
    def update(self):
        super().update()
        self.rotation += 0.2
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        pygame.draw.circle(surface, GREEN, (center_x, center_y), 8)
        pygame.draw.circle(surface, DARK_GREEN, (center_x, center_y), 6)
        
        pygame.draw.circle(surface, LIGHT_GREEN, (center_x - 2, center_y - 2), 2)
        
        s = pygame.Surface((20, 6), pygame.SRCALPHA)
        s.fill((34, 139, 34, 80))
        surface.blit(s, (center_x - 25, center_y - 3))
        
        s2 = pygame.Surface((12, 4), pygame.SRCALPHA)
        s2.fill((34, 139, 34, 120))
        surface.blit(s2, (center_x - 18, center_y - 2))

class SnowPeaBullet(Bullet):
    def __init__(self, x, y, row):
        super().__init__(x, y, row)
        self.damage = 20
        self.frost_particles = []
        self.rotation = 0
    
    def update(self):
        super().update()
        self.rotation += 0.2
        
        for _ in range(2):
            self.frost_particles.append({
                'offset_x': random.randint(-15, 0),
                'offset_y': random.randint(-5, 5),
                'life': 15,
                'size': random.randint(1, 3)
            })
        
        for particle in self.frost_particles[:]:
            particle['life'] -= 1
            particle['offset_x'] -= 1
            if particle['life'] <= 0:
                self.frost_particles.remove(particle)
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        for particle in self.frost_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 15))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (200, 230, 255, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        pygame.draw.circle(surface, CYAN, (center_x, center_y), 9)
        pygame.draw.circle(surface, (150, 220, 255), (center_x, center_y), 7)
        pygame.draw.circle(surface, WHITE, (center_x, center_y), 4)
        
        pygame.draw.circle(surface, WHITE, (center_x - 3, center_y - 3), 2)
        
        s = pygame.Surface((25, 8), pygame.SRCALPHA)
        s.fill((0, 200, 255, 60))
        surface.blit(s, (center_x - 30, center_y - 4))

class FirePeaBullet(Bullet):
    def __init__(self, x, y, row):
        super().__init__(x, y, row)
        self.damage = 40
        self.fire_particles = []
        self.rotation = 0
    
    def update(self):
        super().update()
        self.rotation += 0.2
        
        for _ in range(3):
            self.fire_particles.append({
                'offset_x': random.randint(-18, 0),
                'offset_y': random.randint(-6, 6),
                'life': 12,
                'size': random.randint(2, 5),
                'color': random.choice([RED, ORANGE, YELLOW])
            })
        
        for particle in self.fire_particles[:]:
            particle['life'] -= 1
            particle['offset_x'] -= 1.5
            if particle['life'] <= 0:
                self.fire_particles.remove(particle)
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        for particle in self.fire_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 12))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        pygame.draw.circle(surface, ORANGE, (center_x, center_y), 10)
        pygame.draw.circle(surface, RED, (center_x, center_y), 7)
        pygame.draw.circle(surface, YELLOW, (center_x, center_y), 4)
        
        s = pygame.Surface((30, 10), pygame.SRCALPHA)
        s.fill((255, 100, 0, 80))
        surface.blit(s, (center_x - 35, center_y - 5))

class ProjectileBullet(Bullet):
    def __init__(self, x, y, row, target_x=None, target_y=None):
        super().__init__(x, y, row)
        self.is_projectile = True
        self.start_x = x
        self.start_y = y
        self.target_x = target_x if target_x is not None else (x + 400)
        self.target_y = target_y if target_y is not None else y
        self.arc_height = 80
        self.progress = 0.0
        self.speed = 0.008
        self.has_landed = False
    
    def update(self):
        self.progress += self.speed
        if self.progress >= 1.0:
            self.progress = 1.0
            self.has_landed = True
        
        t = self.progress
        self.x = self.start_x + (self.target_x - self.start_x) * t
        arc_offset = -4 * self.arc_height * t * (1 - t)
        self.y = self.start_y + (self.target_y - self.start_y) * t + arc_offset

class CabbageBullet(ProjectileBullet):
    def __init__(self, x, y, row, target_x=None, target_y=None):
        super().__init__(x, y, row, target_x, target_y)
        self.damage = 40
        self.rotation = 0
        self.arc_height = 100
    
    def update(self):
        super().update()
        self.rotation += 0.15
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        pygame.draw.ellipse(surface, (100, 200, 100), (center_x - 12, center_y - 10, 24, 20))
        pygame.draw.ellipse(surface, (50, 150, 50), (center_x - 12, center_y - 10, 24, 20), 2)
        
        pygame.draw.ellipse(surface, (80, 180, 80), (center_x - 10, center_y - 8, 20, 16))
        
        pygame.draw.rect(surface, (30, 100, 30), (center_x - 3, center_y - 18, 6, 8))

class KernelBullet(ProjectileBullet):
    def __init__(self, x, y, row, target_x=None, target_y=None, is_butter=False):
        if isinstance(target_x, bool):
            is_butter = target_x
            target_x = None
            target_y = None
        super().__init__(x, y, row, target_x, target_y)
        self.damage = 20
        self.is_butter = is_butter
        self.arc_height = 80
    
    def update(self):
        super().update()
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        if self.is_butter:
            pygame.draw.ellipse(surface, (255, 255, 150), (center_x - 10, center_y - 8, 20, 16))
            pygame.draw.ellipse(surface, YELLOW, (center_x - 10, center_y - 8, 20, 16), 2)
            
            pygame.draw.rect(surface, (255, 255, 200), (center_x - 6, center_y - 12, 12, 6))
        else:
            pygame.draw.ellipse(surface, (200, 150, 50), (center_x - 7, center_y - 5, 14, 10))
            pygame.draw.ellipse(surface, (150, 100, 30), (center_x - 7, center_y - 5, 14, 10), 1)
            
            pygame.draw.ellipse(surface, (180, 130, 40), (center_x - 3, center_y - 2, 6, 4))

class MelonBullet(ProjectileBullet):
    def __init__(self, x, y, row, target_x=None, target_y=None, is_winter=False):
        if isinstance(target_x, bool):
            is_winter = target_x
            target_x = None
            target_y = None
        super().__init__(x, y, row, target_x, target_y)
        self.damage = 80
        self.splash_damage = 40
        self.splash_radius = 60
        self.is_winter = is_winter
        self.arc_height = 120
        self.rotation = 0
    
    def update(self):
        super().update()
        self.rotation += 0.1
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        if self.is_winter:
            pygame.draw.ellipse(surface, (150, 200, 255), (center_x - 16, center_y - 14, 32, 28))
            pygame.draw.ellipse(surface, (100, 150, 255), (center_x - 16, center_y - 14, 32, 28), 2)
            
            pygame.draw.ellipse(surface, (180, 220, 255), (center_x - 12, center_y - 10, 24, 20))
            
            pygame.draw.rect(surface, CYAN, (center_x - 4, center_y - 22, 8, 10))
            
            for i in range(3):
                sx = center_x + random.randint(-12, 12)
                sy = center_y + random.randint(-12, 12)
                pygame.draw.circle(surface, WHITE, (sx, sy), 2)
        else:
            pygame.draw.ellipse(surface, (50, 150, 50), (center_x - 16, center_y - 14, 32, 28))
            pygame.draw.ellipse(surface, (30, 100, 30), (center_x - 16, center_y - 14, 32, 28), 2)
            
            pygame.draw.ellipse(surface, (70, 180, 70), (center_x - 12, center_y - 10, 24, 20))
            
            pygame.draw.rect(surface, (20, 80, 20), (center_x - 4, center_y - 22, 8, 10))
            
            pygame.draw.line(surface, (30, 100, 30), (center_x, center_y - 24), (center_x - 6, center_y - 30), 2)
            pygame.draw.line(surface, (30, 100, 30), (center_x, center_y - 24), (center_x + 6, center_y - 30), 2)

class BasketballBullet(ProjectileBullet):
    def __init__(self, x, y, row, target_x=None, target_y=None):
        super().__init__(x, y, row, target_x, target_y)
        self.damage = 300
        self.arc_height = 150
        self.rotation = 0
        self.speed = 0.005
    
    def update(self):
        super().update()
        self.rotation += 0.2
    
    def draw(self, surface):
        center_x = int(self.x)
        center_y = int(self.y)
        
        pygame.draw.circle(surface, (255, 140, 0), (center_x, center_y), 12)
        pygame.draw.circle(surface, (200, 100, 0), (center_x, center_y), 12, 2)
        
        rad = self.rotation
        pygame.draw.line(surface, (150, 50, 0),
                        (center_x + math.cos(rad) * 12, center_y),
                        (center_x + math.cos(rad + math.pi) * 12, center_y), 2)
        
        pygame.draw.line(surface, (150, 50, 0),
                        (center_x, center_y + math.sin(rad) * 12),
                        (center_x, center_y + math.sin(rad + math.pi) * 12), 2)

class JalapenoFire(Bullet):
    def __init__(self, x, y, row, direction=1):
        super().__init__(x, y, row)
        self.damage = 1800
        self.direction = direction
        self.lifetime = 100
        self.fire_particles = []
        self.max_width = SCREEN_WIDTH
        
        for i in range(50):
            self.fire_particles.append({
                'offset_x': random.randint(-self.max_width // 2, self.max_width // 2),
                'offset_y': random.randint(-20, 40),
                'life': random.randint(20, 50),
                'size': random.randint(5, 15),
                'color': random.choice([RED, ORANGE, YELLOW, (255, 150, 0)])
            })
    
    def update(self):
        self.lifetime -= 1
        for particle in self.fire_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] -= random.uniform(0.5, 2)
            if particle['life'] <= 0:
                self.fire_particles.remove(particle)
    
    def is_finished(self):
        return self.lifetime <= 0
    
    def draw(self, surface):
        for particle in self.fire_particles:
            px = self.x + particle['offset_x']
            py = self.y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 50))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))
