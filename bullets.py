import pygame
import math
from constants import *

class Bullet:
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.speed = 6
        self.damage = 20
    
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
        
        import random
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
