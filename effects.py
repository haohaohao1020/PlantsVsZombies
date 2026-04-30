import pygame
import math
import random
from constants import *

class Effect:
    def __init__(self, x, y, start_time):
        self.x = x
        self.y = y
        self.start_time = start_time
        self.duration = 1000
    
    def update(self, current_time):
        pass
    
    def is_finished(self):
        return False
    
    def draw(self, surface, current_time):
        pass

class ExplosionEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 800
        self.particles = []
        self.max_radius = 150
        
        for i in range(30):
            angle = random.uniform(0, 360)
            speed = random.uniform(2, 8)
            self.particles.append({
                'angle': angle,
                'speed': speed,
                'distance': 0,
                'size': random.randint(5, 15),
                'color': random.choice([RED, ORANGE, YELLOW, (255, 100, 0), (255, 200, 0)])
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for particle in self.particles:
            particle['distance'] += particle['speed']
            particle['speed'] *= 0.95
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        flash_alpha = max(0, 255 * (1 - progress * 2))
        if flash_alpha > 0 and progress < 0.3:
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surface.set_alpha(int(flash_alpha * 0.3))
            flash_surface.fill((255, 200, 100))
            surface.blit(flash_surface, (0, 0))
        
        for particle in self.particles:
            rad = math.radians(particle['angle'])
            px = self.x + math.cos(rad) * particle['distance']
            py = self.y + math.sin(rad) * particle['distance']
            
            alpha = max(0, 255 * (1 - progress))
            size = int(particle['size'] * (1 - progress * 0.5))
            size = max(1, size)
            
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], int(alpha)), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))
        
        if progress < 0.5:
            ring_radius = int(self.max_radius * progress * 2)
            ring_alpha = int(255 * (1 - progress * 2))
            pygame.draw.circle(surface, (255, 150, 50, ring_alpha), 
                           (int(self.x), int(self.y)), ring_radius, 5)

class DeathEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 600
        self.particles = []
        
        for i in range(15):
            angle = random.uniform(0, 180)
            speed = random.uniform(1, 4)
            self.particles.append({
                'angle': angle,
                'speed_x': math.cos(math.radians(angle)) * speed,
                'speed_y': -math.sin(math.radians(angle)) * speed - 2,
                'pos_x': x + random.randint(-20, 20),
                'pos_y': y + random.randint(-30, 10),
                'size': random.randint(3, 8),
                'color': random.choice([GRAY, DARK_GRAY, BROWN, DARK_BROWN])
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for particle in self.particles:
            particle['pos_x'] += particle['speed_x']
            particle['pos_y'] += particle['speed_y']
            particle['speed_y'] += 0.15
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        shake = random.randint(-3, 3) if progress < 0.3 else 0
        
        for particle in self.particles:
            alpha = max(0, 255 * (1 - progress))
            size = int(particle['size'] * (1 - progress * 0.3))
            
            if size > 0:
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*particle['color'], int(alpha)), (size, size), size)
                surface.blit(s, (int(particle['pos_x'] - size + shake), int(particle['pos_y'] - size)))

class FreezeEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 500
        self.ice_crystals = []
        
        for i in range(20):
            self.ice_crystals.append({
                'offset_x': random.randint(-30, 30),
                'offset_y': random.randint(-40, 20),
                'size': random.randint(2, 6),
                'rotation': random.uniform(0, 360),
                'rot_speed': random.uniform(-3, 3)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for crystal in self.ice_crystals:
            crystal['offset_y'] += 0.5
            crystal['rotation'] += crystal['rot_speed']
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for crystal in self.ice_crystals:
            alpha = max(0, 255 * (1 - progress))
            size = crystal['size']
            
            s = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
            
            rad = math.radians(crystal['rotation'])
            cx, cy = size * 2, size * 2
            
            for i in range(6):
                angle = rad + math.radians(i * 60)
                end_x = cx + math.cos(angle) * size * 1.5
                end_y = cy + math.sin(angle) * size * 1.5
                pygame.draw.line(s, (200, 240, 255, int(alpha)), (cx, cy), (end_x, end_y), 1)
            
            pygame.draw.circle(s, (255, 255, 255, int(alpha)), (cx, cy), int(size * 0.5))
            
            surface.blit(s, (int(self.x + crystal['offset_x'] - size * 2), 
                            int(self.y + crystal['offset_y'] - size * 2)))
