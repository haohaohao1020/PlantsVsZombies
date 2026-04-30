import pygame
import math
import random
from constants import *

class Sun:
    def __init__(self, x, y, animation_time):
        self.x = x
        self.y = y
        self.target_y = y if y > 0 else random.randint(150, 450)
        self.is_falling = y <= 0
        self.fall_speed = 2
        self.start_time = animation_time
        self.lifetime = 10000
        self.bob_offset = 0
        self.rotation = 0
        self.collected = False
        
        self.ray_angles = [random.uniform(0, 360) for _ in range(8)]
        self.ray_lengths = [random.uniform(0.8, 1.2) for _ in range(8)]
    
    def update(self):
        if self.is_falling:
            if self.y < self.target_y:
                self.y += self.fall_speed
            else:
                self.is_falling = False
        
        self.bob_offset = math.sin(pygame.time.get_ticks() * 0.005) * 3
        self.rotation += 0.02
    
    def is_clicked(self, pos):
        mx, my = pos
        dx = mx - self.x
        dy = my - (self.y + self.bob_offset)
        return (dx * dx + dy * dy) < 25 * 25
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = int(self.x)
        center_y = int(self.y + self.bob_offset)
        
        pulse = 1 + math.sin(elapsed * 0.005) * 0.1
        base_radius = 20
        radius = int(base_radius * pulse)
        
        for i in range(8):
            angle = math.radians(self.ray_angles[i] + elapsed * 0.03)
            ray_length = radius * self.ray_lengths[i] * 1.5
            ray_width = 3
            
            ray_end_x = center_x + math.cos(angle) * ray_length
            ray_end_y = center_y + math.sin(angle) * ray_length
            
            pygame.draw.line(surface, SUN_ORANGE,
                            (center_x, center_y),
                            (ray_end_x, ray_end_y), ray_width)
        
        pygame.draw.circle(surface, SUN_YELLOW, (center_x, center_y), radius)
        pygame.draw.circle(surface, (255, 240, 100), (center_x, center_y), radius - 4)
        pygame.draw.circle(surface, (255, 250, 200), (center_x, center_y), radius - 8)
        
        smile_offset = int(math.sin(elapsed * 0.004) * 2)
        pygame.draw.circle(surface, (200, 150, 0), 
                          (center_x - 5 + smile_offset, center_y - 3), 3)
        pygame.draw.circle(surface, (200, 150, 0), 
                          (center_x + 5 + smile_offset, center_y - 3), 3)
        
        pygame.draw.arc(surface, (200, 150, 0),
                       (center_x - 6, center_y + 1, 12, 8),
                       0, 3.14, 2)
        
        remaining = max(0, 1 - elapsed / self.lifetime)
        if remaining < 0.5:
            s = pygame.Surface((60, 60), pygame.SRCALPHA)
            flash_alpha = int(100 * (1 - remaining * 2) if int(elapsed / 200) % 2 == 0 else 0)
            if flash_alpha > 0:
                pygame.draw.circle(s, (255, 255, 0, flash_alpha), (30, 30), 30)
                surface.blit(s, (center_x - 30, center_y - 30))
