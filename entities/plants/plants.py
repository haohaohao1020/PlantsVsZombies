import pygame
import math
import random
from config import *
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
        self.is_tall = False
        self.is_ground = False
        self.is_pumpkin = False
        self.inner_plant = None
    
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
        self.sun_value = SUN_VALUE
    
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

class TwinSunflower(Sunflower):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.sun_value = TWIN_SUN_VALUE
        self.second_sun_timer = 5000
    
    def can_produce_sun(self):
        return self.sun_timer >= self.sun_interval or self.second_sun_timer >= self.sun_interval
    
    def reset_sun_timer(self):
        if self.sun_timer >= self.sun_interval:
            self.sun_timer = 0
        else:
            self.second_sun_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.second_sun_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 3
        sway_y = -abs(math.sin(elapsed * 0.006)) * 2
        
        center_x = self.x + sway_x
        center_y = self.y + sway_y
        
        pygame.draw.rect(surface, GREEN, (center_x - 8, center_y + 15, 6, 20))
        pygame.draw.rect(surface, GREEN, (center_x + 2, center_y + 15, 6, 20))
        pygame.draw.rect(surface, GREEN, (center_x - 3, center_y + 10, 6, 25))
        
        offsets = [(-15, -5), (15, -5)]
        for offset_x, offset_y in offsets:
            flower_x = center_x + offset_x
            flower_y = center_y + offset_y
            
            for angle in range(0, 360, 45):
                rad = math.radians(angle + elapsed * 0.05)
                petal_x = flower_x + math.cos(rad) * 14
                petal_y = flower_y + math.sin(rad) * 14
                pygame.draw.ellipse(surface, YELLOW, (petal_x - 6, petal_y - 6, 12, 12))
                pygame.draw.ellipse(surface, SUN_ORANGE, (petal_x - 4, petal_y - 4, 8, 8))
            
            pygame.draw.circle(surface, ORANGE, (flower_x, flower_y), 10)
            pygame.draw.circle(surface, (200, 100, 0), (flower_x, flower_y), 7)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 50, self.health, self.max_health)

class Peashooter(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 1500
        self.is_shooting = False
        self.shoot_animation = 0
        self.shoot_count = 1
    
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

class Repeater(Peashooter):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.shoot_count = 2
        self.second_shoot_delay = 200
        self.second_shoot_timer = 0
        self.is_second_shoot = False
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.is_second_shoot:
            self.second_shoot_timer += 16
    
    def reset_shoot_timer(self):
        super().reset_shoot_timer()
        self.is_second_shoot = True
        self.second_shoot_timer = 0
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, GREEN, (center_x - 5, center_y + 8, 10, 28))
        
        leaf1_x = center_x - 20
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 12, leaf1_y - 6, 24, 12))
        
        leaf2_x = center_x + 20
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 12, leaf2_y - 6, 24, 12))
        
        mouth_offset = -2 if self.is_shooting else 0
        pygame.draw.circle(surface, GREEN, (center_x, center_y - 5), 22)
        pygame.draw.circle(surface, DARK_GREEN, (center_x, center_y - 5), 18)
        
        mouth_x = center_x + 18 + mouth_offset
        
        pygame.draw.ellipse(surface, DARK_GREEN, (mouth_x - 5, center_y - 15, 25, 12))
        pygame.draw.ellipse(surface, (30, 80, 30), (mouth_x - 2, center_y - 13, 18, 7))
        
        pygame.draw.ellipse(surface, DARK_GREEN, (mouth_x - 5, center_y + 3, 25, 12))
        pygame.draw.ellipse(surface, (30, 80, 30), (mouth_x - 2, center_y + 5, 18, 7))
        
        if self.is_shooting:
            pygame.draw.circle(surface, YELLOW, (mouth_x + 15, center_y - 9), 4)
            pygame.draw.circle(surface, YELLOW, (mouth_x + 15, center_y + 9), 4)
        
        pygame.draw.circle(surface, WHITE, (center_x - 6, center_y - 10), 7)
        pygame.draw.circle(surface, BLACK, (center_x - 4, center_y - 10), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 6, center_y - 10), 7)
        pygame.draw.circle(surface, BLACK, (center_x + 8, center_y - 10), 3)
        
        pygame.draw.rect(surface, DARK_GREEN, (center_x - 12, center_y - 18, 24, 6))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 45, self.health, self.max_health)

class SplitPea(Peashooter):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.back_shoot_timer = 0
        self.back_shoot_interval = 1500
    
    def can_shoot_back(self):
        return self.back_shoot_timer >= self.back_shoot_interval
    
    def reset_back_shoot_timer(self):
        self.back_shoot_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.back_shoot_timer += 16
    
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
        
        back_mouth_x = center_x - 20
        pygame.draw.ellipse(surface, DARK_GREEN, (back_mouth_x - 20, center_y - 10, 25, 15))
        pygame.draw.ellipse(surface, (30, 80, 30), (back_mouth_x - 17, center_y - 7, 18, 9))
        
        pygame.draw.circle(surface, WHITE, (center_x - 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x - 4, center_y - 10), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 6, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x + 8, center_y - 10), 3)
        
        pygame.draw.circle(surface, WHITE, (center_x - 14, center_y - 10), 4)
        pygame.draw.circle(surface, BLACK, (center_x - 16, center_y - 10), 2)
        pygame.draw.circle(surface, WHITE, (center_x - 2, center_y - 10), 4)
        pygame.draw.circle(surface, BLACK, (center_x, center_y - 10), 2)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class Threepeater(Peashooter):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.shoot_rows = [-1, 0, 1]
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, GREEN, (center_x - 6, center_y + 8, 12, 28))
        
        leaf1_x = center_x - 20
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 14, leaf1_y - 8, 28, 16))
        
        leaf2_x = center_x + 20
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 14, leaf2_y - 8, 28, 16))
        
        mouth_offset = -2 if self.is_shooting else 0
        pygame.draw.circle(surface, GREEN, (center_x, center_y - 5), 22)
        pygame.draw.circle(surface, DARK_GREEN, (center_x, center_y - 5), 18)
        
        for row_offset in [-1, 0, 1]:
            mouth_y = center_y + row_offset * 15
            mouth_x = center_x + 15 + mouth_offset
            pygame.draw.ellipse(surface, DARK_GREEN, (mouth_x - 5, mouth_y - 8, 25, 12))
            pygame.draw.ellipse(surface, (30, 80, 30), (mouth_x - 2, mouth_y - 6, 18, 7))
            
            if self.is_shooting:
                pygame.draw.circle(surface, YELLOW, (mouth_x + 15, mouth_y), 4)
        
        pygame.draw.circle(surface, WHITE, (center_x - 7, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x - 5, center_y - 10), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 7, center_y - 10), 6)
        pygame.draw.circle(surface, BLACK, (center_x + 9, center_y - 10), 3)
        
        pygame.draw.rect(surface, DARK_GREEN, (center_x - 15, center_y - 25, 30, 8))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 45, self.health, self.max_health)

class GatlingPea(Peashooter):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.shoot_count = 4
        self.shoot_interval = 100
        self.rapid_fire = False
        self.rapid_fire_shots = 0
        self.rapid_fire_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.rapid_fire:
            self.rapid_fire_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, DARK_GREEN, (center_x - 8, center_y + 5, 16, 32))
        
        leaf1_x = center_x - 22
        leaf1_y = center_y + 28
        pygame.draw.ellipse(surface, (50, 150, 50), (leaf1_x - 14, leaf1_y - 6, 28, 12))
        
        leaf2_x = center_x + 22
        leaf2_y = center_y + 23
        pygame.draw.ellipse(surface, (50, 150, 50), (leaf2_x - 14, leaf2_y - 6, 28, 12))
        
        mouth_offset = -2 if self.is_shooting else 0
        pygame.draw.rect(surface, DARK_GREEN, (center_x - 20, center_y - 25, 40, 35))
        pygame.draw.rect(surface, (30, 100, 30), (center_x - 18, center_y - 23, 36, 31))
        
        mouth_x = center_x + 20 + mouth_offset
        barrel_positions = [
            (mouth_x, center_y - 15),
            (mouth_x, center_y - 5),
            (mouth_x, center_y + 5),
            (mouth_x, center_y + 15),
        ]
        
        for bx, by in barrel_positions:
            pygame.draw.rect(surface, (50, 80, 50), (bx - 5, by - 6, 25, 12))
            pygame.draw.rect(surface, (30, 60, 30), (bx + 15, by - 4, 8, 8))
        
        if self.is_shooting:
            for bx, by in barrel_positions:
                pygame.draw.circle(surface, YELLOW, (bx + 25, by), 4)
        
        pygame.draw.circle(surface, WHITE, (center_x - 8, center_y - 8), 7)
        pygame.draw.circle(surface, BLACK, (center_x - 6, center_y - 8), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 8, center_y - 8), 7)
        pygame.draw.circle(surface, BLACK, (center_x + 10, center_y - 8), 3)
        
        pygame.draw.rect(surface, GRAY, (center_x - 15, center_y - 32, 30, 10))
        pygame.draw.rect(surface, DARK_GRAY, (center_x - 15, center_y - 32, 30, 10), 2)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 50, self.health, self.max_health)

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
            s = pygame.Surface((4, 4), pygame.SRCALPHA)
            s.fill((*CYAN, alpha))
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
        
        pygame.draw.circle(surface, (173, 216, 230), 
                          (center_x + 5, center_y - 15), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class CabbagePult(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 2850
        self.is_shooting = False
        self.shoot_animation = 0
    
    def can_shoot(self):
        return self.shoot_timer >= self.shoot_interval
    
    def reset_shoot_timer(self):
        self.shoot_timer = 0
        self.is_shooting = True
        self.shoot_animation = 15
    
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
        
        pygame.draw.rect(surface, GREEN, (center_x - 6, center_y + 10, 12, 28))
        
        leaf1_x = center_x - 20
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 14, leaf1_y - 8, 28, 16))
        
        leaf2_x = center_x + 20
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 14, leaf2_y - 8, 28, 16))
        
        shoot_bob = -5 if self.is_shooting else 0
        pygame.draw.circle(surface, (80, 180, 80), (center_x, center_y - 20 + shoot_bob), 22)
        pygame.draw.circle(surface, (50, 150, 50), (center_x, center_y - 20 + shoot_bob), 18)
        pygame.draw.circle(surface, (30, 120, 30), (center_x, center_y - 20 + shoot_bob), 14)
        
        pygame.draw.ellipse(surface, (60, 160, 60), (center_x - 15, center_y - 25 + shoot_bob, 30, 12))
        
        pygame.draw.rect(surface, (20, 80, 20), (center_x - 4, center_y - 38 + shoot_bob, 8, 10))
        
        pygame.draw.circle(surface, WHITE, (center_x - 7, center_y - 8), 6)
        pygame.draw.circle(surface, BLACK, (center_x - 5, center_y - 8), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 7, center_y - 8), 6)
        pygame.draw.circle(surface, BLACK, (center_x + 9, center_y - 8), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 50, self.health, self.max_health)

class KernelPult(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 2850
        self.is_shooting = False
        self.shoot_animation = 0
        self.butter_chance = BUTTER_CHANCE
    
    def can_shoot(self):
        return self.shoot_timer >= self.shoot_interval
    
    def reset_shoot_timer(self):
        self.shoot_timer = 0
        self.is_shooting = True
        self.shoot_animation = 15
    
    def should_throw_butter(self):
        return random.random() < self.butter_chance
    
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
        
        pygame.draw.rect(surface, GREEN, (center_x - 5, center_y + 10, 10, 28))
        
        leaf1_x = center_x - 18
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 12, leaf1_y - 6, 24, 12))
        
        leaf2_x = center_x + 18
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 12, leaf2_y - 6, 24, 12))
        
        shoot_bob = -5 if self.is_shooting else 0
        
        pygame.draw.ellipse(surface, (180, 150, 80), (center_x - 18, center_y - 25 + shoot_bob, 36, 30))
        pygame.draw.ellipse(surface, (150, 120, 60), (center_x - 18, center_y - 25 + shoot_bob, 36, 30), 2)
        
        rows = 6
        cols = 8
        for i in range(rows):
            for j in range(cols):
                offset_x = -12 + j * 3.2
                offset_y = -20 + i * 4.2 + shoot_bob
                if j % 2 == 1:
                    offset_x -= 1.6
                    offset_y += 2.1
                
                if abs(center_x + offset_x - center_x) < 15 and abs(center_y + offset_y - (center_y - 10 + shoot_bob)) < 12:
                    pygame.draw.ellipse(surface, (220, 180, 100), (center_x + offset_x - 2, center_y + offset_y - 1.5, 4, 3))
        
        pygame.draw.rect(surface, (30, 80, 30), (center_x - 4, center_y - 42 + shoot_bob, 8, 10))
        pygame.draw.ellipse(surface, (80, 180, 80), (center_x - 10, center_y - 48 + shoot_bob, 20, 12))
        
        pygame.draw.circle(surface, WHITE, (center_x - 7, center_y - 5), 6)
        pygame.draw.circle(surface, BLACK, (center_x - 5, center_y - 5), 3)
        pygame.draw.circle(surface, WHITE, (center_x + 7, center_y - 5), 6)
        pygame.draw.circle(surface, BLACK, (center_x + 9, center_y - 5), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 55, self.health, self.max_health)

class MelonPult(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 2850
        self.is_shooting = False
        self.shoot_animation = 0
        self.is_winter = False
    
    def can_shoot(self):
        return self.shoot_timer >= self.shoot_interval
    
    def reset_shoot_timer(self):
        self.shoot_timer = 0
        self.is_shooting = True
        self.shoot_animation = 20
    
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
        
        pygame.draw.rect(surface, GREEN if not self.is_winter else CYAN, (center_x - 7, center_y + 12, 14, 28))
        
        leaf1_x = center_x - 22
        leaf1_y = center_y + 28
        pygame.draw.ellipse(surface, LIGHT_GREEN if not self.is_winter else (150, 220, 255), (leaf1_x - 16, leaf1_y - 10, 32, 20))
        
        leaf2_x = center_x + 22
        leaf2_y = center_y + 23
        pygame.draw.ellipse(surface, LIGHT_GREEN if not self.is_winter else (150, 220, 255), (leaf2_x - 16, leaf2_y - 10, 32, 20))
        
        shoot_bob = -8 if self.is_shooting else 0
        
        body_color = (50, 150, 50) if not self.is_winter else (120, 180, 255)
        outline_color = (30, 100, 30) if not self.is_winter else (80, 140, 220)
        inner_color = (70, 180, 70) if not self.is_winter else (150, 200, 255)
        
        pygame.draw.ellipse(surface, body_color, (center_x - 22, center_y - 40 + shoot_bob, 44, 40))
        pygame.draw.ellipse(surface, outline_color, (center_x - 22, center_y - 40 + shoot_bob, 44, 40), 2)
        pygame.draw.ellipse(surface, inner_color, (center_x - 18, center_y - 36 + shoot_bob, 36, 32))
        
        pygame.draw.arc(surface, outline_color, (center_x - 18, center_y - 35 + shoot_bob, 36, 30), 0, 3.14, 3)
        
        for i in range(3):
            stripe_y = -32 + i * 12 + shoot_bob
            pygame.draw.ellipse(surface, outline_color, (center_x - 16, center_y + stripe_y, 32, 8), 2)
        
        pygame.draw.rect(surface, (20, 80, 20), (center_x - 5, center_y - 58 + shoot_bob, 10, 12))
        
        if self.is_winter:
            pygame.draw.ellipse(surface, CYAN, (center_x - 18, center_y - 45 + shoot_bob, 36, 12))
            pygame.draw.ellipse(surface, WHITE, (center_x - 14, center_y - 43 + shoot_bob, 28, 8))
            
            for i in range(4):
                fx = center_x + random.randint(-18, 18)
                fy = center_y + random.randint(-45, -5) + shoot_bob
                pygame.draw.circle(surface, WHITE, (fx, fy), 2)
        
        pygame.draw.circle(surface, WHITE, (center_x - 10, center_y - 18), 8)
        pygame.draw.circle(surface, BLACK, (center_x - 7, center_y - 18), 4)
        pygame.draw.circle(surface, WHITE, (center_x + 10, center_y - 18), 8)
        pygame.draw.circle(surface, BLACK, (center_x + 13, center_y - 18), 4)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class WinterMelon(MelonPult):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.is_winter = True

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

class TallNut(Wallnut):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 800
        self.max_health = 800
        self.is_tall = True
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.ellipse(surface, BROWN, (center_x - 25, center_y - 45, 50, 80))
        pygame.draw.ellipse(surface, DARK_BROWN, (center_x - 25, center_y - 45, 50, 80), 2)
        pygame.draw.ellipse(surface, (160, 100, 60), (center_x - 22, center_y - 42, 44, 74))
        
        for i in range(5):
            y_offset = -35 + i * 16
            width = 38 - i * 4
            pygame.draw.arc(surface, DARK_BROWN, 
                           (center_x - width/2, center_y + y_offset - 6, width, 12),
                           0, 3.14, 2)
        
        if self.health < self.max_health * 0.5:
            crack_color = (50, 30, 10)
            pygame.draw.line(surface, crack_color, 
                           (center_x - 18, center_y - 25),
                           (center_x + 8, center_y + 15), 4)
            pygame.draw.line(surface, crack_color,
                           (center_x + 15, center_y - 35),
                           (center_x - 8, center_y + 5), 3)
        
        pygame.draw.circle(surface, BLACK, (center_x - 10, center_y - 20), 5)
        pygame.draw.circle(surface, WHITE, (center_x - 11, center_y - 21), 2)
        pygame.draw.circle(surface, BLACK, (center_x + 10, center_y - 20), 5)
        pygame.draw.circle(surface, WHITE, (center_x + 9, center_y - 21), 2)
        
        pygame.draw.arc(surface, DARK_BROWN, 
                       (center_x - 15, center_y - 5, 30, 15),
                       0, 3.14, 4)
        
        pygame.draw.rect(surface, DARK_GRAY, (center_x - 30, center_y + 10, 60, 15))
        pygame.draw.rect(surface, GRAY, (center_x - 28, center_y + 12, 56, 11))
        pygame.draw.line(surface, BLACK, (center_x, center_y + 10), (center_x, center_y + 25), 2)
        
        for i in range(3):
            bolt_x = -22 + i * 22
            pygame.draw.circle(surface, SILVER, (center_x + bolt_x, center_y + 17), 4)
            pygame.draw.circle(surface, DARK_GRAY, (center_x + bolt_x, center_y + 17), 4, 1)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 60, self.health, self.max_health)

class Pumpkin(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 400
        self.max_health = 400
        self.is_pumpkin = True
        self.inner_plant = None
    
    def update(self, animation_time):
        super().update(animation_time)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.ellipse(surface, (200, 100, 0), (center_x - 32, center_y - 30, 64, 60))
        pygame.draw.ellipse(surface, (160, 80, 0), (center_x - 32, center_y - 30, 64, 60), 2)
        pygame.draw.ellipse(surface, (220, 120, 0), (center_x - 28, center_y - 26, 56, 52))
        
        for i in range(5):
            rib_x = -25 + i * 12.5
            pygame.draw.ellipse(surface, (160, 80, 0), (center_x + rib_x - 3, center_y - 28, 6, 56))
        
        pygame.draw.rect(surface, (50, 120, 50), (center_x - 5, center_y - 42, 10, 15))
        pygame.draw.ellipse(surface, (30, 100, 30), (center_x - 12, center_y - 48, 24, 10))
        
        eye_color = (0, 0, 0)
        if self.health < self.max_health * 0.5:
            eye_color = (100, 50, 0)
        
        pygame.draw.polygon(surface, eye_color, [
            (center_x - 15, center_y - 15),
            (center_x - 8, center_y - 25),
            (center_x - 5, center_y - 15)
        ])
        pygame.draw.polygon(surface, eye_color, [
            (center_x + 5, center_y - 15),
            (center_x + 8, center_y - 25),
            (center_x + 15, center_y - 15)
        ])
        
        pygame.draw.circle(surface, YELLOW, (center_x - 9, center_y - 18), 3)
        pygame.draw.circle(surface, YELLOW, (center_x + 9, center_y - 18), 3)
        
        mouth_teeth = [
            (center_x - 15, center_y + 5),
            (center_x - 15, center_y + 15),
            (center_x + 15, center_y + 15),
            (center_x + 15, center_y + 5),
            (center_x + 10, center_y + 5),
            (center_x + 10, center_y + 10),
            (center_x + 5, center_y + 10),
            (center_x + 5, center_y + 5),
            (center_x - 5, center_y + 5),
            (center_x - 5, center_y + 10),
            (center_x - 10, center_y + 10),
            (center_x - 10, center_y + 5),
        ]
        pygame.draw.polygon(surface, eye_color, mouth_teeth)
        
        if self.health < self.max_health * 0.5:
            crack_color = (80, 40, 0)
            pygame.draw.line(surface, crack_color, 
                           (center_x - 20, center_y - 20),
                           (center_x + 10, center_y + 10), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 55, self.health, self.max_health)

class Spikeweed(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 200
        self.max_health = 200
        self.is_ground = True
        self.damage_timer = 0
        self.damage_interval = SPIKEWEED_INTERVAL
        self.damage = SPIKEWEED_DAMAGE
        self.is_steel = False
    
    def can_attack(self):
        return self.damage_timer >= self.damage_interval
    
    def reset_damage_timer(self):
        self.damage_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.damage_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 0.5
        
        center_x = self.x + sway_x
        center_y = self.y + 25
        
        base_color = (80, 80, 80) if not self.is_steel else (150, 150, 150)
        spike_color = (60, 60, 60) if not self.is_steel else (180, 180, 180)
        highlight_color = (100, 100, 100) if not self.is_steel else (200, 200, 200)
        
        pygame.draw.rect(surface, base_color, (center_x - 25, center_y - 5, 50, 15))
        pygame.draw.rect(surface, spike_color, (center_x - 25, center_y - 5, 50, 15), 1)
        
        spike_count = 6 if not self.is_steel else 8
        for i in range(spike_count):
            spike_x = center_x - 20 + i * (45 / (spike_count - 1))
            
            pygame.draw.polygon(surface, spike_color, [
                (spike_x - 4, center_y - 5),
                (spike_x, center_y - 25),
                (spike_x + 4, center_y - 5)
            ])
            
            pygame.draw.polygon(surface, highlight_color, [
                (spike_x - 2, center_y - 8),
                (spike_x, center_y - 22),
                (spike_x + 1, center_y - 8)
            ])
        
        if self.is_steel:
            for i in range(3):
                spike_x = center_x - 15 + i * 15
                
                pygame.draw.polygon(surface, (160, 160, 160), [
                    (spike_x - 5, center_y - 5),
                    (spike_x, center_y - 30),
                    (spike_x + 5, center_y - 5)
                ])
                
                pygame.draw.polygon(surface, GOLD, [
                    (spike_x - 2, center_y - 10),
                    (spike_x, center_y - 28),
                    (spike_x + 2, center_y - 10)
                ])
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 10, self.health, self.max_health)

class Spikerock(Spikeweed):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 400
        self.max_health = 400
        self.is_steel = True
        self.damage = 40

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

class Jalapeno(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.fuse_timer = 0
        self.fuse_time = 800
        self.damage = JALAPENO_DAMAGE
        self.fire_particles = []
    
    def should_explode(self):
        return self.fuse_timer >= self.fuse_time
    
    def update(self, animation_time):
        super().update(animation_time)
        self.fuse_timer += 16
        
        if random.random() < 0.2:
            self.fire_particles.append({
                'offset_x': random.randint(-15, 15),
                'offset_y': random.randint(-20, 10),
                'life': 20,
                'size': random.randint(3, 6),
                'color': random.choice([RED, ORANGE, YELLOW])
            })
        
        for particle in self.fire_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] -= 1
            if particle['life'] <= 0:
                self.fire_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        shake_x = random.randint(-1, 1) if self.fuse_timer > 300 else 0
        shake_y = random.randint(-1, 1) if self.fuse_timer > 300 else 0
        
        center_x = self.x + shake_x
        center_y = self.y + shake_y
        
        for particle in self.fire_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 20))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))
        
        pygame.draw.ellipse(surface, (0, 120, 0), (center_x - 5, center_y - 35, 10, 12))
        
        rad = math.radians(15)
        pygame.draw.ellipse(surface, DARK_GREEN, (center_x - 8, center_y - 25, 8, 15))
        pygame.draw.ellipse(surface, DARK_GREEN, (center_x + 3, center_y - 28, 8, 18))
        
        body_points = [
            (center_x - 12, center_y - 18),
            (center_x - 15, center_y - 5),
            (center_x - 18, center_y + 10),
            (center_x - 15, center_y + 25),
            (center_x - 5, center_y + 30),
            (center_x + 5, center_y + 28),
            (center_x + 12, center_y + 20),
            (center_x + 15, center_y + 5),
            (center_x + 12, center_y - 10),
            (center_x + 5, center_y - 18),
        ]
        pygame.draw.polygon(surface, (50, 180, 50), body_points)
        pygame.draw.polygon(surface, (30, 120, 30), body_points, 2)
        
        highlight_points = [
            (center_x - 8, center_y - 15),
            (center_x - 10, center_y - 2),
            (center_x - 12, center_y + 8),
            (center_x - 8, center_y + 22),
            (center_x - 2, center_y + 26),
        ]
        pygame.draw.polygon(surface, (80, 200, 80), highlight_points)
        
        for i in range(3):
            vein_y = -12 + i * 12
            pygame.draw.line(surface, (30, 100, 30),
                           (center_x - 10, center_y + vein_y),
                           (center_x + 10, center_y + vein_y), 1)
        
        if self.fuse_timer > 200:
            flicker_color = (255, int(150 * (1 - self.fuse_timer / self.fuse_time)), 0)
            pygame.draw.circle(surface, flicker_color, (center_x, center_y), 25)
            pygame.draw.circle(surface, YELLOW, (center_x, center_y), 15)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 45, self.health, self.max_health)

class PotatoMine(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.arm_timer = 0
        self.arm_time = POTATO_MINE_ARM_TIME
        self.is_armed = False
        self.damage = 1800
        self.is_ground = True
    
    def should_explode(self):
        return self.is_armed
    
    def update(self, animation_time):
        super().update(animation_time)
        if not self.is_armed:
            self.arm_timer += 16
            if self.arm_timer >= self.arm_time:
                self.is_armed = True
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        bob_offset = math.sin(elapsed * 0.005) * 2 if self.is_armed else 0
        
        center_x = self.x
        center_y = self.y + 20 + bob_offset
        
        pygame.draw.ellipse(surface, (80, 50, 30), (center_x - 30, center_y - 5, 60, 25))
        
        if not self.is_armed:
            pygame.draw.ellipse(surface, (120, 90, 60), (center_x - 18, center_y - 20, 36, 25))
            pygame.draw.ellipse(surface, (100, 70, 40), (center_x - 18, center_y - 20, 36, 25), 2)
            
            for i in range(3):
                eye_y = -12 + i * 8
                pygame.draw.ellipse(surface, (80, 60, 35), (center_x - 12, center_y + eye_y, 24, 6))
            
            pygame.draw.circle(surface, WHITE, (center_x - 6, center_y - 12), 4)
            pygame.draw.circle(surface, BLACK, (center_x - 5, center_y - 12), 2)
            pygame.draw.circle(surface, WHITE, (center_x + 6, center_y - 12), 4)
            pygame.draw.circle(surface, BLACK, (center_x + 7, center_y - 12), 2)
            
            mouth_arc = pygame.Rect(center_x - 8, center_y - 2, 16, 12)
            pygame.draw.arc(surface, (60, 40, 20), mouth_arc, 0, 3.14, 2)
        else:
            pygame.draw.ellipse(surface, (100, 70, 50), (center_x - 20, center_y - 15, 40, 30))
            pygame.draw.ellipse(surface, (80, 50, 30), (center_x - 20, center_y - 15, 40, 30), 2)
            
            pygame.draw.ellipse(surface, (120, 90, 60), (center_x - 16, center_y - 12, 32, 24))
            
            pygame.draw.line(surface, (255, 0, 0),
                           (center_x - 10, center_y - 8),
                           (center_x - 4, center_y - 2), 2)
            pygame.draw.line(surface, (255, 0, 0),
                           (center_x - 4, center_y - 8),
                           (center_x - 10, center_y - 2), 2)
            pygame.draw.line(surface, (255, 0, 0),
                           (center_x + 4, center_y - 8),
                           (center_x + 10, center_y - 2), 2)
            pygame.draw.line(surface, (255, 0, 0),
                           (center_x + 10, center_y - 8),
                           (center_x + 4, center_y - 2), 2)
            
            pygame.draw.rect(surface, BLACK, (center_x - 12, center_y, 24, 8))
            pygame.draw.rect(surface, WHITE, (center_x - 10, center_y + 2, 20, 4))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 5, self.health, self.max_health)

class Chomper(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.shoot_timer = 0
        self.shoot_interval = 1500
        self.is_digesting = False
        self.digest_timer = 0
        self.digest_time = CHOMPER_DIGEST_TIME
        self.is_biting = False
        self.bite_animation = 0
    
    def can_bite(self):
        return self.shoot_timer >= self.shoot_interval and not self.is_digesting
    
    def start_digesting(self):
        self.is_digesting = True
        self.digest_timer = 0
        self.is_biting = True
        self.bite_animation = 20
    
    def update(self, animation_time):
        super().update(animation_time)
        self.shoot_timer += 16
        
        if self.is_digesting:
            self.digest_timer += 16
            if self.digest_timer >= self.digest_time:
                self.is_digesting = False
        
        if self.bite_animation > 0:
            self.bite_animation -= 1
        else:
            self.is_biting = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, GREEN, (center_x - 6, center_y + 8, 12, 28))
        
        leaf1_x = center_x - 20
        leaf1_y = center_y + 25
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf1_x - 14, leaf1_y - 6, 28, 12))
        
        leaf2_x = center_x + 20
        leaf2_y = center_y + 20
        pygame.draw.ellipse(surface, LIGHT_GREEN, (leaf2_x - 14, leaf2_y - 6, 28, 12))
        
        mouth_open = 15 if self.is_biting else 8
        if self.is_digesting:
            mouth_open = 3
        
        pygame.draw.circle(surface, GREEN, (center_x, center_y - 5), 22)
        pygame.draw.circle(surface, DARK_GREEN, (center_x, center_y - 5), 18)
        
        mouth_rect = pygame.Rect(center_x + 5, center_y - mouth_open, 25, mouth_open * 2)
        pygame.draw.ellipse(surface, (200, 50, 50), mouth_rect)
        pygame.draw.ellipse(surface, (150, 30, 30), mouth_rect, 2)
        
        if self.is_biting:
            pygame.draw.polygon(surface, WHITE, [
                (center_x + 10, center_y - 5),
                (center_x + 15, center_y - 2),
                (center_x + 10, center_y + 1),
            ])
            pygame.draw.polygon(surface, WHITE, [
                (center_x + 10, center_y + 5),
                (center_x + 15, center_y + 2),
                (center_x + 10, center_y - 1),
            ])
        
        pygame.draw.circle(surface, WHITE, (center_x - 8, center_y - 12), 7)
        pygame.draw.circle(surface, BLACK, (center_x - 5, center_y - 12), 4)
        pygame.draw.circle(surface, WHITE, (center_x + 8, center_y - 12), 7)
        pygame.draw.circle(surface, BLACK, (center_x + 11, center_y - 12), 4)
        
        if self.is_digesting:
            pygame.draw.arc(surface, DARK_GREEN,
                           (center_x - 15, center_y + 8, 30, 15),
                           0, 3.14, 3)
            dig_phase = (self.digest_timer / self.digest_time)
            if dig_phase < 0.5:
                for i in range(3):
                    bx = center_x + random.randint(5, 15)
                    by = center_y + random.randint(-8, 8)
                    pygame.draw.circle(surface, (80, 60, 40), (bx, by), 3)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class GloomShroom(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.attack_timer = 0
        self.attack_interval = 1500
        self.damage = 20
        self.range = 120
        self.is_attacking = False
        self.attack_animation = 0
        self.spore_particles = []
    
    def can_attack(self):
        return self.attack_timer >= self.attack_interval
    
    def reset_attack_timer(self):
        self.attack_timer = 0
        self.is_attacking = True
        self.attack_animation = 15
    
    def update(self, animation_time):
        super().update(animation_time)
        self.attack_timer += 16
        if self.attack_animation > 0:
            self.attack_animation -= 1
        else:
            self.is_attacking = False
        
        if random.random() < 0.05:
            self.spore_particles.append({
                'offset_x': random.randint(-60, 60),
                'offset_y': random.randint(-40, 40),
                'life': 40,
                'size': random.randint(2, 4)
            })
        
        for particle in self.spore_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += 0.5
            if particle['life'] <= 0:
                self.spore_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        for particle in self.spore_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 40))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*DARK_PURPLE, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        stem_width = 8 if not self.is_attacking else 6
        pygame.draw.rect(surface, (80, 50, 120), (center_x - stem_width//2, center_y + 5, stem_width, 30))
        
        cap_pulse = 1.0 + math.sin(elapsed * 0.004) * 0.05
        cap_radius = 25 * cap_pulse
        
        pygame.draw.ellipse(surface, DARK_PURPLE, 
                          (center_x - cap_radius, center_y - 15, cap_radius * 2, 25))
        pygame.draw.ellipse(surface, (60, 30, 100), 
                          (center_x - cap_radius, center_y - 15, cap_radius * 2, 25), 2)
        
        spot_offsets = [(-12, -8), (0, -5), (12, -8), (-6, -2), (8, -3)]
        for sx, sy in spot_offsets:
            pygame.draw.circle(surface, (40, 20, 70), (center_x + sx, center_y + sy), 3)
        
        pygame.draw.ellipse(surface, (100, 60, 150), 
                          (center_x - 18, center_y - 5, 36, 15))
        
        eye_offset = -1 if self.is_attacking else 0
        pygame.draw.circle(surface, RED, (center_x - 6 + eye_offset, center_y + 2), 4)
        pygame.draw.circle(surface, RED, (center_x + 6 + eye_offset, center_y + 2), 4)
        pygame.draw.circle(surface, BLACK, (center_x - 6 + eye_offset, center_y + 2), 2)
        pygame.draw.circle(surface, BLACK, (center_x + 6 + eye_offset, center_y + 2), 2)
        
        if self.is_attacking:
            pulse_radius = int(self.range * (1 - self.attack_animation / 15))
            pulse_alpha = int(100 * (self.attack_animation / 15))
            if pulse_alpha > 0:
                s = pygame.Surface((pulse_radius * 2, pulse_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*PURPLE, pulse_alpha), (pulse_radius, pulse_radius), pulse_radius, 5)
                surface.blit(s, (center_x - pulse_radius, center_y - pulse_radius))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class Torchwood(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 300
        self.max_health = 300
        self.fire_particles = []
        self.torch_intensity = 1.0
    
    def update(self, animation_time):
        super().update(animation_time)
        
        for _ in range(3):
            self.fire_particles.append({
                'offset_x': random.randint(-10, 10),
                'offset_y': random.randint(-30, -5),
                'life': 15,
                'size': random.randint(3, 7),
                'speed_y': random.uniform(-1, -0.5),
                'color': random.choice([RED, ORANGE, YELLOW])
            })
        
        for particle in self.fire_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += particle['speed_y']
            particle['offset_x'] += random.uniform(-0.5, 0.5)
            if particle['life'] <= 0:
                self.fire_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.002) * 0.5
        
        center_x = self.x + sway_x
        center_y = self.y
        
        for particle in self.fire_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 15))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        pygame.draw.rect(surface, (150, 80, 40), (center_x - 10, center_y - 10, 20, 45))
        pygame.draw.rect(surface, (120, 60, 30), (center_x - 10, center_y - 10, 20, 45), 2)
        
        bark_lines = [(-6, 5), (3, 15), (-2, 25)]
        for bx, by in bark_lines:
            pygame.draw.line(surface, (80, 40, 20),
                           (center_x + bx, center_y + by - 5),
                           (center_x + bx + 2, center_y + by + 5), 1)
        
        torch_bob = math.sin(elapsed * 0.01) * 2
        pygame.draw.ellipse(surface, BROWN, 
                          (center_x - 15, center_y - 35 + torch_bob, 30, 25))
        pygame.draw.ellipse(surface, DARK_BROWN, 
                          (center_x - 15, center_y - 35 + torch_bob, 30, 25), 2)
        
        flame_height = 25 + math.sin(elapsed * 0.02) * 5
        flame_points = [
            (center_x, center_y - 40 - flame_height + torch_bob),
            (center_x - 12, center_y - 35 + torch_bob),
            (center_x + 12, center_y - 35 + torch_bob),
        ]
        pygame.draw.polygon(surface, ORANGE, flame_points)
        
        inner_flame = [
            (center_x, center_y - 40 - flame_height * 0.6 + torch_bob),
            (center_x - 6, center_y - 35 + torch_bob),
            (center_x + 6, center_y - 35 + torch_bob),
        ]
        pygame.draw.polygon(surface, YELLOW, inner_flame)
        
        for i in range(5):
            fx = center_x + random.randint(-8, 8)
            fy = center_y - 45 - random.randint(0, 15) + torch_bob
            pygame.draw.circle(surface, YELLOW, (fx, fy), random.randint(1, 3))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 60, self.health, self.max_health)

class Plantern(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.light_radius = 150
        self.light_pulse = 0
        self.glow_particles = []
    
    def update(self, animation_time):
        super().update(animation_time)
        self.light_pulse += 0.05
        
        if random.random() < 0.1:
            self.glow_particles.append({
                'offset_x': random.randint(-self.light_radius, self.light_radius),
                'offset_y': random.randint(-self.light_radius, self.light_radius),
                'life': 30,
                'size': random.randint(2, 4),
                'speed_y': random.uniform(-0.5, 0.5)
            })
        
        for particle in self.glow_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += particle['speed_y']
            if particle['life'] <= 0:
                self.glow_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pulse_intensity = 0.7 + math.sin(self.light_pulse) * 0.3
        current_radius = int(self.light_radius * pulse_intensity)
        
        s = pygame.Surface((current_radius * 2, current_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*YELLOW, 30), (current_radius, current_radius), current_radius)
        surface.blit(s, (center_x - current_radius, center_y - current_radius))
        
        for particle in self.glow_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 30))
            size = particle['size']
            s2 = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s2, (*GOLD, alpha), (size, size), size)
            surface.blit(s2, (px - size, py - size))
        
        pygame.draw.rect(surface, (100, 70, 40), (center_x - 4, center_y + 5, 8, 30))
        
        lantern_size = 1.0 + math.sin(elapsed * 0.004) * 0.05
        pygame.draw.ellipse(surface, (200, 150, 50), 
                          (center_x - 18 * lantern_size, center_y - 30, 36 * lantern_size, 35))
        pygame.draw.ellipse(surface, (150, 100, 30), 
                          (center_x - 18 * lantern_size, center_y - 30, 36 * lantern_size, 35), 2)
        
        pygame.draw.ellipse(surface, (220, 180, 100), 
                          (center_x - 14 * lantern_size, center_y - 25, 28 * lantern_size, 25))
        
        flame_glow = 0.5 + math.sin(elapsed * 0.008) * 0.3
        s3 = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(s3, (*YELLOW, int(200 * flame_glow)), (15, 15), 10)
        surface.blit(s3, (center_x - 15, center_y - 20))
        
        pygame.draw.line(surface, (80, 50, 20),
                       (center_x - 12, center_y - 5),
                       (center_x + 12, center_y - 5), 2)
        pygame.draw.line(surface, (80, 50, 20),
                       (center_x - 10, center_y + 5),
                       (center_x + 10, center_y + 5), 2)
        pygame.draw.line(surface, (80, 50, 20),
                       (center_x - 5, center_y - 15),
                       (center_x - 5, center_y + 10), 1)
        pygame.draw.line(surface, (80, 50, 20),
                       (center_x + 5, center_y - 15),
                       (center_x + 5, center_y + 10), 1)
        
        pygame.draw.rect(surface, (50, 80, 50), (center_x - 5, center_y - 42, 10, 12))
        pygame.draw.ellipse(surface, (80, 120, 80), (center_x - 8, center_y - 48, 16, 10))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 55, self.health, self.max_health)

class Blover(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.is_blowing = False
        self.blow_timer = 0
        self.blow_duration = 1000
        self.leaf_rotation = 0
    
    def start_blowing(self):
        self.is_blowing = True
        self.blow_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.leaf_rotation += 0.02
        
        if self.is_blowing:
            self.blow_timer += 16
            if self.blow_timer >= self.blow_duration:
                self.is_blowing = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 2
        
        center_x = self.x + sway_x
        center_y = self.y
        
        pygame.draw.rect(surface, (60, 120, 60), (center_x - 3, center_y + 5, 6, 35))
        
        leaf_count = 4
        leaf_size = 1.2 if self.is_blowing else 1.0
        
        for i in range(leaf_count):
            angle = self.leaf_rotation + (i / leaf_count) * 6.28
            leaf_length = 25 * leaf_size
            leaf_width = 12 * leaf_size
            
            leaf_x = center_x + math.cos(angle) * 8
            leaf_y = center_y - 5 + math.sin(angle) * 8
            
            leaf_surface = pygame.Surface((leaf_width * 2, leaf_length * 2), pygame.SRCALPHA)
            leaf_center = (leaf_width, leaf_length)
            
            pygame.draw.ellipse(leaf_surface, LIGHT_GREEN, 
                              (leaf_center[0] - leaf_width, leaf_center[1] - leaf_length, 
                               leaf_width * 2, leaf_length * 2))
            pygame.draw.ellipse(leaf_surface, (50, 150, 50), 
                              (leaf_center[0] - leaf_width, leaf_center[1] - leaf_length, 
                               leaf_width * 2, leaf_length * 2), 1)
            
            pygame.draw.line(leaf_surface, (40, 120, 40),
                           leaf_center,
                           (leaf_center[0], leaf_center[1] - leaf_length * 0.8), 1)
            
            rotated_leaf = pygame.transform.rotate(leaf_surface, math.degrees(angle))
            leaf_rect = rotated_leaf.get_rect(center=(int(leaf_x), int(leaf_y)))
            surface.blit(rotated_leaf, leaf_rect)
        
        core_size = 12
        pygame.draw.circle(surface, (80, 150, 80), (center_x, center_y - 5), core_size)
        pygame.draw.circle(surface, (60, 120, 60), (center_x, center_y - 5), core_size, 2)
        
        pygame.draw.circle(surface, (100, 180, 100), (center_x, center_y - 5), core_size - 3)
        
        if self.is_blowing:
            wind_intensity = 1.0 - (self.blow_timer / self.blow_duration)
            for i in range(8):
                wx = center_x + random.randint(20, 200)
                wy = center_y + random.randint(-30, 30)
                alpha = int(200 * wind_intensity)
                pygame.draw.line(surface, (*WHITE, alpha),
                               (wx, wy), (wx + random.randint(15, 40), wy), 2)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class CoffeeBean(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.is_used = False
        self.use_timer = 0
        self.use_duration = 500
    
    def use(self):
        self.is_used = True
        self.use_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.is_used:
            self.use_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        sway_x = math.sin(elapsed * 0.003) * 1
        
        center_x = self.x + sway_x
        center_y = self.y
        
        if self.is_used:
            pulse = 1.0 + (self.use_timer / self.use_duration) * 2
            alpha = int(255 * (1 - self.use_timer / self.use_duration))
            if alpha > 0:
                s = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.circle(s, (*GOLD, alpha), (40, 40), int(30 * pulse))
                surface.blit(s, (center_x - 40, center_y - 40))
            return
        
        bean_points = [
            (center_x - 8, center_y - 15),
            (center_x - 12, center_y - 5),
            (center_x - 12, center_y + 8),
            (center_x - 8, center_y + 15),
            (center_x + 8, center_y + 15),
            (center_x + 12, center_y + 8),
            (center_x + 12, center_y - 5),
            (center_x + 8, center_y - 15),
        ]
        pygame.draw.polygon(surface, (120, 80, 40), bean_points)
        pygame.draw.polygon(surface, (80, 50, 25), bean_points, 2)
        
        pygame.draw.ellipse(surface, (150, 100, 60), (center_x - 6, center_y - 10, 12, 20))
        
        pygame.draw.line(surface, (60, 40, 20),
                       (center_x - 6, center_y - 8),
                       (center_x - 6, center_y + 8), 1)
        pygame.draw.line(surface, (60, 40, 20),
                       (center_x + 6, center_y - 8),
                       (center_x + 6, center_y + 8), 1)
        
        for i in range(2):
            sy = -8 + i * 12
            pygame.draw.arc(surface, (60, 40, 20),
                           (center_x - 8, center_y + sy, 16, 8),
                           0.2, 2.9, 1)
        
        steam_points = [
            (center_x - 5, center_y - 18),
            (center_x, center_y - 25),
            (center_x + 5, center_y - 18),
        ]
        pygame.draw.polygon(surface, (200, 200, 200), steam_points)
        pygame.draw.ellipse(surface, (180, 180, 180), (center_x - 3, center_y - 30, 6, 8))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 35, self.health, self.max_health)

class LilyPad(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.is_lily_pad = True
        self.top_plant = None
        self.bob_phase = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.bob_phase += 0.05
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        bob_offset = math.sin(self.bob_phase) * 2
        
        center_x = self.x
        center_y = self.y + bob_offset
        
        pad_radius = 35
        
        pygame.draw.ellipse(surface, (34, 139, 34), 
                          (center_x - pad_radius, center_y - pad_radius // 2, 
                           pad_radius * 2, pad_radius))
        pygame.draw.ellipse(surface, (50, 180, 50), 
                          (center_x - pad_radius + 3, center_y - pad_radius // 2 + 2, 
                           pad_radius * 2 - 6, pad_radius - 4))
        
        pygame.draw.polygon(surface, (200, 180, 150), [
            (center_x, center_y),
            (center_x - 15, center_y + 15),
            (center_x + 15, center_y + 15),
        ])
        
        vein_points = [
            (center_x, center_y - 5),
            (center_x - 25, center_y + 5),
            (center_x - 20, center_y - 5),
            (center_x + 25, center_y + 5),
            (center_x + 20, center_y - 5),
        ]
        
        pygame.draw.line(surface, (30, 100, 30), 
                        (center_x, center_y - 5), (center_x - 25, center_y + 5), 1)
        pygame.draw.line(surface, (30, 100, 30), 
                        (center_x, center_y - 5), (center_x + 25, center_y + 5), 1)
        pygame.draw.line(surface, (30, 100, 30), 
                        (center_x, center_y - 5), (center_x - 20, center_y - 5), 1)
        pygame.draw.line(surface, (30, 100, 30), 
                        (center_x, center_y - 5), (center_x + 20, center_y - 5), 1)
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 25, self.health, self.max_health)

class TangleKelp(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.is_aquatic = True
        self.attack_timer = 0
        self.attack_interval = 1000
        self.damage = 50
        self.range = 80
        self.is_attacking = False
        self.attack_animation = 0
        self.has_used = False
        self.kelp_phase = 0
    
    def can_attack(self):
        return self.attack_timer >= self.attack_interval and not self.has_used
    
    def reset_attack_timer(self):
        self.attack_timer = 0
        self.is_attacking = True
        self.attack_animation = 30
        self.has_used = True
    
    def update(self, animation_time):
        super().update(animation_time)
        self.attack_timer += 16
        self.kelp_phase += 0.03
        if self.attack_animation > 0:
            self.attack_animation -= 1
        else:
            self.is_attacking = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        
        center_x = self.x
        center_y = self.y
        
        sway_offset = math.sin(self.kelp_phase) * 5
        
        for i in range(5):
            kelp_x = center_x - 20 + i * 10
            kelp_height = 50 + math.sin(self.kelp_phase + i * 0.5) * 10
            sway_x = sway_offset * (0.5 + i * 0.1)
            
            pygame.draw.ellipse(surface, (34, 100, 34),
                              (kelp_x - 3 + sway_x, center_y + 10, 6, kelp_height))
            pygame.draw.ellipse(surface, (50, 150, 50),
                              (kelp_x - 1.5 + sway_x, center_y + 12, 3, kelp_height - 4))
        
        if self.is_attacking:
            attack_intensity = self.attack_animation / 30
            for i in range(8):
                angle = (i / 8) * 6.28 + elapsed * 0.01
                radius = 30 * (1 - attack_intensity) + 50 * attack_intensity
                sx = center_x + math.cos(angle) * radius
                sy = center_y + math.sin(angle) * radius
                pygame.draw.circle(surface, (100, 200, 100), (int(sx), int(sy)), 3)
        
        if self.has_used:
            s = pygame.Surface((80, 80), pygame.SRCALPHA)
            s.fill((100, 100, 100, 100))
            surface.blit(s, (center_x - 40, center_y - 40))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)

class SeaShroom(Plant):
    def __init__(self, x, y, row, col, animation_time):
        super().__init__(x, y, row, col, animation_time)
        self.health = 100
        self.max_health = 100
        self.is_aquatic = True
        self.attack_timer = 0
        self.attack_interval = 2000
        self.damage = 20
        self.range = 150
        self.is_attacking = False
        self.attack_animation = 0
        self.spore_particles = []
        self.glow_phase = 0
    
    def can_attack(self):
        return self.attack_timer >= self.attack_interval
    
    def reset_attack_timer(self):
        self.attack_timer = 0
        self.is_attacking = True
        self.attack_animation = 20
    
    def update(self, animation_time):
        super().update(animation_time)
        self.attack_timer += 16
        self.glow_phase += 0.05
        if self.attack_animation > 0:
            self.attack_animation -= 1
        else:
            self.is_attacking = False
        
        if random.random() < 0.1:
            self.spore_particles.append({
                'offset_x': random.randint(-30, 30),
                'offset_y': random.randint(-40, 20),
                'life': 30,
                'size': random.randint(2, 4)
            })
        
        for particle in self.spore_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += 0.5
            if particle['life'] <= 0:
                self.spore_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        
        center_x = self.x
        center_y = self.y
        
        for particle in self.spore_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 30))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*CYAN, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        glow_intensity = 0.5 + math.sin(self.glow_phase) * 0.3
        glow_radius = 40
        s = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*CYAN, int(50 * glow_intensity)), (glow_radius, glow_radius), glow_radius)
        surface.blit(s, (center_x - glow_radius, center_y - glow_radius))
        
        stem_height = 20
        pygame.draw.rect(surface, (60, 40, 80), 
                        (center_x - 4, center_y + 5, 8, stem_height))
        
        cap_width = 24
        cap_height = 16
        pygame.draw.ellipse(surface, (80, 50, 120),
                          (center_x - cap_width // 2, center_y - cap_height, 
                           cap_width, cap_height * 2))
        pygame.draw.ellipse(surface, (60, 30, 100),
                          (center_x - cap_width // 2 + 2, center_y - cap_height + 2, 
                           cap_width - 4, cap_height * 2 - 4))
        
        spot_offsets = [(-8, -5), (0, -8), (8, -5), (-4, 0), (4, 0)]
        for sx, sy in spot_offsets:
            pygame.draw.circle(surface, (40, 20, 70), (center_x + sx, center_y + sy), 2)
        
        pygame.draw.ellipse(surface, (100, 70, 150),
                          (center_x - 10, center_y - 5, 20, 10))
        
        if self.is_attacking:
            spore_radius = int(self.range * (1 - self.attack_animation / 20))
            spore_alpha = int(100 * (self.attack_animation / 20))
            if spore_alpha > 0:
                s2 = pygame.Surface((spore_radius * 2, spore_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(s2, (*CYAN, spore_alpha), (spore_radius, spore_radius), spore_radius, 3)
                surface.blit(s2, (center_x - spore_radius, center_y - spore_radius))
        
        if self.health < self.max_health:
            draw_health_bar(surface, self.x, self.y - 40, self.health, self.max_health)