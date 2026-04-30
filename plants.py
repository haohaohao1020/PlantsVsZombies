import pygame
import math
from constants import *
from ui import draw_health_bar

class Plant:
    def __init__(self, x, y, row, col, animation_time):
        self.x = x
        self.y = y
        self.row = row
        self.col = col
        self.health = 100
        self.max_health = 100
        self.sway_offset = 0
        self.start_time = animation_time
    
    def update(self, animation_time):
        elapsed = animation_time - self.start_time
        self.sway_offset = math.sin(elapsed * 0.003) * 3
    
    def take_damage(self, damage):
        self.health -= damage
    
    def draw(self, surface, animation_time):
        pass

class Sunflower(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.sun_timer = 0
        self.sun_interval = SUNFLOWER_SUN_INTERVAL
    
    def can_produce_sun(self):
        return self.sun_timer >= self.sun_interval
    
    def reset_sun_timer(self):
        self.sun_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.sun_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 3
        sway_y = -abs(math.sin(elapsed * 0.006)) * 2
        
        center_x = self.x + sway_x
        center_y = self.y + sway_y
        
        pygame.draw.rect(surface, GREEN, (center_x - 4, center_y + 10, 8, 25))
        
        leaf_angle = elapsed * 0.002
        leaf1_x = center_x - 15 + math.cos(leaf_angle) * 5
        leaf1_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 10, leaf1_y - 5, 20, 10))
        
        leaf2_x = center_x + 15 + math.cos(leaf_angle + 3.14) * 5
        leaf2_y = center_y + 15
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 10, leaf2_y - 5, 20, 10))
        
        for angle in range(0, 360, 45):
            rad = math.radians(angle + elapsed * 0.05)
            petal_x = center_x + math.cos(rad) * 18
            petal_y = center_y - 10 + math.sin(rad) * 18
            pygame.draw.ellipse(surface, YELLOW, (petal_x - 8, petal_y - 8, 16, 16))
            pygame.draw.ellipse(surface, SUN_ORANGE, (petal_x - 6, petal_y - 6, 12, 12))
        
        pygame.draw.circle(surface, ORANGE, (center_x, center_y - 10), 14)
        pygame.draw.circle(surface, (200, 100, 0), (center_x, center_y - 10), 10)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 45, self.health, self.max_health)

class Peashooter(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 1500
        self.is_shooting = False
        self.shoot_animation = 0
    
    def can_shoot(self):
        return self.shoot_timer >= self.shoot_interval
    
    def reset_shoot_timer(self):
        self.shoot_timer = 0
        self.is_shooting = True
        self.shoot_animation = 10
    
    def update(self, animation_time):
        super().update(animation_time)
        self.shoot_timer += 16
        if self.shoot_animation > 0:
            self.shoot_animation -= 1
        else:
            self.is_shooting = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, GREEN, (center_x - 5, center_y + 8, 10, 28))
        
        leaf1_x = center_x - 18
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 12, leaf1_y - 6, 24, 12))
        
        leaf2_x = center_x + 18
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 12, leaf2_y - 6, 24, 12))
        
        mouth_offset = -2 if self.is_shooting else 0
        pygame.draw.circle(surface, GREEN, (center_x, center_y - 5), 20)
        pygame.draw.circle(surface, DARK_GREEN, (center_x, center_y - 5), 16)
        
        mouth_x = center_x + 15 + mouth_offset
        pygame.draw.ellipse(surface, DARK_GREEN, (mouth_x - 5, center_y - 10, 25, 15))
        pygame.draw.ellipse(surface, (30, 80, 30), (mouth_x - 2, center_y - 7, 18, 9))
        
        if self.is_shooting:
            pygame.draw.circle(surface, YELLOW, (mouth_x + 15, center_y - 2), 5)
        
        pygame.draw.circle(surface, WHITE, (center_x - 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x - 4, center_y - 10), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x + 8, center_y - 10), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class Wallnut(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 400
        self.max_health = 400
    
    def update(self, animation_time):
        super().update(animation_time)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.ellipse(surface, BROWN, (center_x - 28, center_y - 25, 56, 55))
        pygame.draw.ellipse(surface, DARK_BROWN, (center_x - 28, center_y - 25, 56, 55), 2)
        
        for i in range(3):
            y_offset = -15 + i * 12
            width = 40 - i * 8
            pygame.draw.arc(surface, DARK_BROWN, 
                           (center_x - width/2, center_y + y_offset - 8, width, 16),
                           0, 3.14, 2)
        
        if self.health < self.max_health * 0.5:
            crack_color = (50, 30, 10)
            pygame.draw.line(surface, crack_color, 
                           (center_x - 15, center_y - 10),
                           (center_x + 5, center_y + 15), 3)
            pygame.draw.line(surface, crack_color,
                           (center_x + 10, center_y - 15),
                           (center_x - 5, center_y + 10), 2)
        
        pygame.draw.circle(surface, BLACK, (center_x - 10, center_y - 5), 4)
        pygame.draw.circle(surface, WHITE, (center_x - 11, center_y - 6), 1)
        pygame.draw.circle(surface, BLACK, (center_x + 10, center_y - 5), 4)
        pygame.draw.circle(surface, WHITE, (center_x + 9, center_y - 6), 1)
        
        pygame.draw.arc(surface, DARK_BROWN, 
                       (center_x - 12, center_y + 5, 24, 12),
                       0, 3.14, 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class CherryBomb(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.fuse_timer = 0
        self.fuse_time = 1000
        self.exploding = False
        self.shake_offset = 0
    
    def should_explode(self):
        return self.fuse_timer >= self.fuse_time
    
    def update(self, animation_time):
        super().update(animation_time)
        self.fuse_timer += 16
        self.shake_offset = (random.randint(-3, 3) if self.fuse_timer > 500 else 0)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        shake_x = random.randint(-2, 2) if self.fuse_timer > 400 else 0
        shake_y = random.randint(-2, 2) if self.fuse_timer > 400 else 0
        
        center_x = self.x + shake_x
        center_y = self.y + shake_y
        
        pygame.draw.rect(surface, GREEN, (center_x - 3, center_y - 35, 6, 15))
        
        pygame.draw.circle(surface, RED, (center_x - 12, center_y - 15), 14)
        pygame.draw.circle(surface, (200, 0, 0), (center_x - 12, center_y - 15), 11)
        
        pygame.draw.circle(surface, RED, (center_x + 12, center_y - 15), 14)
        pygame.draw.circle(surface, (200, 0, 0), (center_x + 12, center_y - 15), 11)
        
        pygame.draw.circle(surface, (180, 0, 0), (center_x, center_y - 5), 10)
        
        if self.fuse_timer > 200:
            flicker_intensity = (self.fuse_timer / self.fuse_time)
            spark_color = (255, int(255 * (1 - flicker_intensity)), 0)
            pygame.draw.circle(surface, spark_color, (center_x, center_y - 38), 5)
            
            for i in range(3):
                angle = elapsed * 0.01 + i * 2
                spark_x = center_x + math.cos(angle) * (5 + i * 2)
                spark_y = center_y - 40 + math.sin(angle) * 3
                pygame.draw.circle(surface, YELLOW, (int(spark_x), int(spark_y)), 2)
        
        pygame.draw.circle(surface, WHITE, (center_x - 16, center_y - 18), 4)
        pygame.draw.circle(surface, BLACK, (center_x - 15, center_y - 18), 2)
        pygame.draw.circle(surface, WHITE, (center_x + 8, center_y - 18), 4)
        pygame.draw.circle(surface, BLACK, (center_x + 9, center_y - 18), 2)
        
        pygame.draw.line(surface, BLACK,
                        (center_x - 20, center_y - 25),
                        (center_x - 8, center_y - 22), 2)
        pygame.draw.line(surface, BLACK,
                        (center_x + 16, center_y - 25),
                        (center_x + 4, center_y - 22), 2)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 55, self.health, self.max_health)

class SnowPea(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 1500
        self.is_shooting = False
        self.shoot_animation = 0
        self.frost_particles = []
    
    def can_shoot(self):
        return self.shoot_timer >= self.shoot_interval
    
    def reset_shoot_timer(self):
        self.shoot_timer = 0
        self.is_shooting = True
        self.shoot_animation = 10
    
    def update(self, animation_time):
        super().update(animation_time)
        self.shoot_timer += 16
        if self.shoot_animation > 0:
            self.shoot_animation -= 1
        else:
            self.is_shooting = False
        
        if random.random() < 0.1:
            self.frost_particles.append({
                'x': random.randint(-20, 20),
                'y': random.randint(-30, 10),
                'life': 30,
                'speed': random.uniform(0.5, 1.5)
            })
        
        for particle in self.frost_particles[:]:
            particle['life'] -= 1
            particle['y'] += particle['speed']
            if particle['life'] <= 0:
                self.frost_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        for particle in self.frost_particles:
            px = center_x + particle['x']
            py = center_y + particle['y']
            alpha = int(255 * (particle['life'] / 30))
            s = pygame.Surface((4, 4))
            s.set_alpha(alpha)
            s.fill(CYAN)
            surface.blit(s, (px - 2, py - 2))
        
        pygame.draw.rect(surface, CYAN, (center_x - 5, center_y + 8, 10, 28))
        
        leaf1_x = center_x - 18
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, (100, 200, 200), (leaf1_x - 12, leaf1_y - 6, 24, 12))
        
        leaf2_x = center_x + 18
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, (100, 200, 200), (leaf2_x - 12, leaf2_y - 6, 24, 12))
        
        mouth_offset = -2 if self.is_shooting else 0
        pygame.draw.circle(surface, CYAN, (center_x, center_y - 5), 20)
        pygame.draw.circle(surface, BLUE, (center_x, center_y - 5), 16)
        
        mouth_x = center_x + 15 + mouth_offset
        pygame.draw.ellipse(surface, BLUE, (mouth_x - 5, center_y - 10, 25, 15))
        pygame.draw.ellipse(surface, (0, 80, 120), (mouth_x - 2, center_y - 7, 18, 9))
        
        if self.is_shooting:
            pygame.draw.circle(surface, WHITE, (mouth_x + 15, center_y - 2), 5)
        
        pygame.draw.circle(surface, WHITE, (center_x - 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLUE, (center_x - 4, center_y - 10), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLUE, (center_x + 8, center_y - 10), 3)
        
        pygame.draw.circle(surface, LIGHT_BLUE if 'LIGHT_BLUE' in dir() else (173, 216, 230), 
                          (center_x + 5, center_y - 15), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

import random
