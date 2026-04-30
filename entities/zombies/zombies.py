import pygame
import math
import random
from config import *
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

class PoleVaulterZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.6
        self.damage = 20
        self.has_pole = True
        self.is_jumping = False
        self.jump_timer = 0
        self.jump_duration = 800
        self.jump_start_x = 0
        self.jump_height = 60
    
    def start_jump(self):
        self.is_jumping = True
        self.jump_timer = 0
        self.jump_start_x = self.x
    
    def update(self, animation_time):
        super().update(animation_time)
        
        if self.is_jumping:
            self.jump_timer += 16
            if self.jump_timer >= self.jump_duration:
                self.is_jumping = False
                self.has_pole = False
                self.speed = 0.3
            else:
                current_speed = self.speed * 0.5 if self.is_slowed else self.speed
                self.x -= current_speed * 2

class FootballZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 500
        self.max_health = 500
        self.speed = 0.5
        self.damage = 30
        self.armor = 300
        self.max_armor = 300
        self.helmet_broken = False
    
    def take_damage(self, damage):
        if self.armor > 0:
            armor_damage = min(damage, self.armor)
            self.armor -= armor_damage
            damage -= armor_damage
            if self.armor <= 0 and not self.helmet_broken:
                self.helmet_broken = True
        self.health -= damage
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        if not self.helmet_broken:
            pygame.draw.ellipse(surface, (30, 80, 180),
                               (center_x - 15, center_y - 55, 30, 15))
            pygame.draw.ellipse(surface, (50, 100, 200),
                               (center_x - 12, center_y - 65, 24, 12))
            pygame.draw.ellipse(surface, (20, 50, 150),
                               (center_x - 12, center_y - 65, 24, 12), 2)
        
        body_color = (30, 80, 180)
        pygame.draw.ellipse(surface, body_color,
                           (center_x - 18, center_y - 18, 36, 48))
        pygame.draw.ellipse(surface, (20, 50, 150),
                           (center_x - 18, center_y - 18, 36, 48), 2)
        
        pygame.draw.ellipse(surface, WHITE,
                           (center_x - 6, center_y - 5, 12, 16))
        pygame.draw.line(surface, (30, 80, 180),
                        (center_x - 6, center_y),
                        (center_x + 6, center_y), 3)
        
        pygame.draw.ellipse(surface, (30, 80, 180),
                           (center_x - 12, center_y + 20, 10, 22))
        pygame.draw.ellipse(surface, (30, 80, 180),
                           (center_x + 2, center_y + 20, 10, 22))
        
        pygame.draw.ellipse(surface, (150, 150, 150),
                           (center_x - 14, center_y + 35, 14, 10))
        pygame.draw.ellipse(surface, (150, 150, 150),
                           (center_x, center_y + 35, 14, 10))
        
        draw_health_bar(surface, self.x, self.y - 75, self.health, self.max_health)
        if self.max_armor > 0:
            draw_health_bar(surface, self.x, self.y - 85, self.armor, self.max_armor, width=30, height=4)

class PogoZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.4
        self.damage = 20
        self.has_pogo = True
        self.jump_phase = 0
        self.is_in_air = False
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.has_pogo:
            self.jump_phase += 0.1
            if math.sin(self.jump_phase) > 0.8:
                self.is_in_air = True
            else:
                self.is_in_air = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.has_pogo:
            bounce_offset = abs(math.sin(self.jump_phase)) * 30
            center_y -= bounce_offset
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        if self.has_pogo:
            pygame.draw.rect(surface, (200, 50, 50),
                           (center_x - 8, center_y - 48, 16, 12))
            pygame.draw.rect(surface, (150, 30, 30),
                           (center_x - 8, center_y - 48, 16, 12), 2)
            
            pygame.draw.rect(surface, (100, 100, 100),
                           (center_x - 2, center_y + 25, 4, 60))
            
            spring_y = center_y + 65
            for i in range(4):
                pygame.draw.arc(surface, (80, 80, 80),
                               (center_x - 8, spring_y + i * 6, 16, 8),
                               0, 3.14, 2)
            
            pygame.draw.ellipse(surface, (60, 60, 60),
                               (center_x - 10, center_y + 85, 20, 8))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class DancingZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.2
        self.damage = 20
        self.has_summoned = False
        self.summon_timer = 0
        self.dance_phase = 0
        self.is_dancing = True
    
    def update(self, animation_time):
        super().update(animation_time)
        self.dance_phase += 0.15
        
        if not self.has_summoned and not self.is_attacking:
            self.summon_timer += 16
            if self.summon_timer >= 2000:
                self.has_summoned = True
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        dance_offset = math.sin(self.dance_phase) * 10
        center_x += dance_offset
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        pygame.draw.polygon(surface, (50, 50, 80),
                           [(center_x - 18, center_y - 48),
                            (center_x, center_y - 68),
                            (center_x + 18, center_y - 48)])
        pygame.draw.polygon(surface, (30, 30, 60),
                           [(center_x - 18, center_y - 48),
                            (center_x, center_y - 68),
                            (center_x + 18, center_y - 48)], 2)
        
        pygame.draw.ellipse(surface, (40, 40, 70),
                           (center_x - 18, center_y - 20, 36, 45))
        
        arm_swing = math.sin(self.dance_phase * 2) * 25
        pygame.draw.ellipse(surface, (40, 40, 70),
                           (center_x - 28, center_y - 15 + arm_swing, 12, 30))
        pygame.draw.ellipse(surface, (40, 40, 70),
                           (center_x + 16, center_y - 15 - arm_swing, 12, 30))
        
        pygame.draw.rect(surface, (30, 30, 60),
                        (center_x - 8, center_y + 18, 6, 25))
        pygame.draw.rect(surface, (30, 30, 60),
                        (center_x + 2, center_y + 18, 6, 25))
        
        draw_health_bar(surface, self.x, self.y - 70, self.health, self.max_health)

class BackupDancerZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 150
        self.max_health = 150
        self.speed = 0.25
        self.damage = 15
        self.dance_phase = random.random() * 6.28
    
    def update(self, animation_time):
        super().update(animation_time)
        self.dance_phase += 0.15
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        dance_offset = math.sin(self.dance_phase) * 8
        center_x += dance_offset
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        pygame.draw.polygon(surface, (60, 60, 90),
                           [(center_x - 15, center_y - 48),
                            (center_x, center_y - 65),
                            (center_x + 15, center_y - 48)])
        
        pygame.draw.ellipse(surface, (50, 50, 80),
                           (center_x - 16, center_y - 18, 32, 42))
        
        arm_swing = math.sin(self.dance_phase * 2) * 20
        pygame.draw.ellipse(surface, (50, 50, 80),
                           (center_x - 26, center_y - 12 + arm_swing, 10, 28))
        pygame.draw.ellipse(surface, (50, 50, 80),
                           (center_x + 16, center_y - 12 - arm_swing, 10, 28))
        
        draw_health_bar(surface, self.x, self.y - 68, self.health, self.max_health)

class BalloonZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 150
        self.max_health = 150
        self.speed = 0.35
        self.damage = 15
        self.has_balloon = True
        self.float_phase = 0
        self.float_height = 50
        self.is_falling = False
        self.fall_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.has_balloon:
            self.float_phase += 0.08
        elif self.is_falling:
            self.fall_timer += 16
            if self.fall_timer >= 500:
                self.is_falling = False
    
    def pop_balloon(self):
        self.has_balloon = False
        self.is_falling = True
        self.fall_timer = 0
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.has_balloon:
            float_offset = math.sin(self.float_phase) * 15
            center_y -= (self.float_height + float_offset)
        
        if self.is_falling:
            fall_offset = 50 * (1 - self.fall_timer / 500)
            center_y -= fall_offset
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        if self.has_balloon:
            pygame.draw.line(surface, (150, 100, 100),
                           (center_x, center_y - 50),
                           (center_x, center_y - 110), 1)
            
            balloon_color = (255, 150, 150)
            balloon_outline = (200, 100, 100)
            
            pygame.draw.ellipse(surface, balloon_color,
                               (center_x - 18, center_y - 125, 36, 30))
            pygame.draw.ellipse(surface, balloon_outline,
                               (center_x - 18, center_y - 125, 36, 30), 2)
            
            pygame.draw.polygon(surface, balloon_outline,
                               [(center_x - 5, center_y - 95),
                                (center_x + 5, center_y - 95),
                                (center_x, center_y - 88)])
            
            pygame.draw.ellipse(surface, (255, 200, 200),
                               (center_x - 10, center_y - 120, 8, 12))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class InvisibleZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.35
        self.damage = 20
        self.is_revealed = False
        self.reveal_timer = 0
    
    def reveal(self):
        self.is_revealed = True
        self.reveal_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.is_revealed:
            self.reveal_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if not self.is_revealed:
            if self.is_attacking:
                s = pygame.Surface((60, 120), pygame.SRCALPHA)
                s.fill((150, 150, 150, 30))
                surface.blit(s, (center_x - 30, center_y - 50))
                return
            return
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        outline_surface = pygame.Surface((80, 140), pygame.SRCALPHA)
        pygame.draw.ellipse(outline_surface, (255, 255, 0, 100),
                           (10, 20, 60, 100), 3)
        surface.blit(outline_surface, (center_x - 40, center_y - 70))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class MinerZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 250
        self.max_health = 250
        self.speed = 0.3
        self.damage = 25
        self.is_underground = False
        self.dig_timer = 0
        self.dig_duration = 1000
        self.emerging = False
        self.emerge_timer = 0
        self.target_x = 0
        self.has_emerged = False
    
    def start_digging(self, target_x):
        self.is_underground = True
        self.dig_timer = 0
        self.target_x = target_x
    
    def update(self, animation_time):
        super().update(animation_time)
        
        if self.is_underground:
            self.dig_timer += 16
            if self.dig_timer >= self.dig_duration:
                self.is_underground = False
                self.emerging = True
                self.emerge_timer = 0
                self.x = self.target_x
        
        if self.emerging:
            self.emerge_timer += 16
            if self.emerge_timer >= 500:
                self.emerging = False
                self.has_emerged = True
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.is_underground:
            pygame.draw.ellipse(surface, (100, 80, 60),
                               (center_x - 25, center_y + 30, 50, 20))
            pygame.draw.ellipse(surface, (80, 60, 40),
                               (center_x - 25, center_y + 30, 50, 20), 2)
            return
        
        if self.emerging:
            emerge_ratio = self.emerge_timer / 500
            center_y += 50 * (1 - emerge_ratio)
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        pygame.draw.ellipse(surface, (200, 150, 50),
                           (center_x - 15, center_y - 55, 30, 18))
        pygame.draw.rect(surface, (180, 130, 40),
                        (center_x - 5, center_y - 60, 10, 8))
        
        pygame.draw.line(surface, (100, 100, 100),
                        (center_x + 10, center_y - 10),
                        (center_x + 30, center_y + 20), 3)
        
        pygame.draw.rect(surface, (120, 80, 40),
                        (center_x + 25, center_y + 15, 15, 20))
        pygame.draw.rect(surface, (80, 60, 30),
                        (center_x + 25, center_y + 15, 15, 20), 1)
        
        draw_health_bar(surface, self.x, self.y - 70, self.health, self.max_health)

class SnowmanZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 300
        self.max_health = 300
        self.speed = 0.25
        self.damage = 20
        self.is_melting = False
        self.melt_timer = 0
        self.melt_duration = 1000
    
    def start_melting(self):
        self.is_melting = True
        self.melt_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        if self.is_melting:
            self.melt_timer += 16
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.is_melting:
            melt_ratio = self.melt_timer / self.melt_duration
            shrink = 1 - melt_ratio * 0.5
            center_y += melt_ratio * 20
        else:
            shrink = 1.0
        
        pygame.draw.ellipse(surface, WHITE,
                           (center_x - 20 * shrink, center_y + 5, 40 * shrink, 35 * shrink))
        pygame.draw.ellipse(surface, (220, 220, 220),
                           (center_x - 20 * shrink, center_y + 5, 40 * shrink, 35 * shrink), 2)
        
        pygame.draw.ellipse(surface, WHITE,
                           (center_x - 15 * shrink, center_y - 20, 30 * shrink, 28 * shrink))
        pygame.draw.ellipse(surface, (220, 220, 220),
                           (center_x - 15 * shrink, center_y - 20, 30 * shrink, 28 * shrink), 2)
        
        pygame.draw.ellipse(surface, WHITE,
                           (center_x - 10 * shrink, center_y - 45, 20 * shrink, 20 * shrink))
        pygame.draw.ellipse(surface, (220, 220, 220),
                           (center_x - 10 * shrink, center_y - 45, 20 * shrink, 20 * shrink), 2)
        
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 5 * shrink, center_y - 42, 4 * shrink, 4 * shrink))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 3 * shrink, center_y - 42, 4 * shrink, 4 * shrink))
        
        pygame.draw.rect(surface, ORANGE,
                        (center_x + 4 * shrink, center_y - 38, 12 * shrink, 4 * shrink))
        
        pygame.draw.arc(surface, BLACK,
                       (center_x - 5 * shrink, center_y - 32, 10 * shrink, 8),
                       0, 3.14, 2)
        
        button_positions = [(-3, -8), (-4, 8), (-3, 20)]
        for bx, by in button_positions:
            pygame.draw.circle(surface, BLACK,
                             (int(center_x + bx * shrink), int(center_y + by)),
                             int(3 * shrink))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class CatapultZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 400
        self.max_health = 400
        self.speed = 0.15
        self.damage = 20
        self.attack_timer = 0
        self.attack_interval = 5000
        self.has_basketball = True
        self.is_aiming = False
        self.aim_timer = 0
    
    def can_attack(self):
        return self.attack_timer >= self.attack_interval
    
    def reset_attack(self):
        self.attack_timer = 0
        self.is_aiming = True
        self.aim_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.attack_timer += 16
        
        if self.is_aiming:
            self.aim_timer += 16
            if self.aim_timer >= 500:
                self.is_aiming = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        pygame.draw.rect(surface, (80, 60, 40),
                        (center_x - 30, center_y + 10, 60, 35))
        pygame.draw.rect(surface, (60, 40, 20),
                        (center_x - 30, center_y + 10, 60, 35), 2)
        
        pygame.draw.circle(surface, (40, 40, 40),
                          (center_x - 22, center_y + 45), 10)
        pygame.draw.circle(surface, (40, 40, 40),
                          (center_x + 22, center_y + 45), 10)
        pygame.draw.circle(surface, (60, 60, 60),
                          (center_x - 22, center_y + 45), 10, 2)
        pygame.draw.circle(surface, (60, 60, 60),
                          (center_x + 22, center_y + 45), 10, 2)
        
        arm_angle = 0.8 if self.is_aiming else 0
        arm_length = 40
        arm_end_x = center_x - math.cos(arm_angle) * arm_length
        arm_end_y = center_y - 10 - math.sin(arm_angle) * arm_length
        
        pygame.draw.line(surface, (100, 80, 60),
                        (center_x - 5, center_y + 5),
                        (arm_end_x, arm_end_y), 4)
        
        pygame.draw.ellipse(surface, (80, 60, 40),
                           (center_x - 25, center_y - 15, 15, 15))
        
        if self.has_basketball:
            basketball_x = center_x - 17
            basketball_y = center_y - 7
            
            pygame.draw.circle(surface, (255, 120, 50),
                              (int(basketball_x), int(basketball_y)), 10)
            pygame.draw.circle(surface, (200, 80, 30),
                              (int(basketball_x), int(basketball_y)), 10, 2)
            
            pygame.draw.line(surface, BLACK,
                           (basketball_x - 8, basketball_y),
                           (basketball_x + 8, basketball_y), 1)
        
        zombie_body_x = center_x + 5
        zombie_body_y = center_y - 5
        
        pygame.draw.ellipse(surface, (120, 120, 100),
                           (zombie_body_x - 12, zombie_body_y - 15, 24, 35))
        
        pygame.draw.ellipse(surface, (200, 180, 160),
                           (zombie_body_x - 10, zombie_body_y - 35, 20, 22))
        
        draw_health_bar(surface, self.x, self.y - 50, self.health, self.max_health)

class Gargantuar(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 1500
        self.max_health = 1500
        self.speed = 0.15
        self.damage = 50
        self.has_sign = True
        self.is_swinging = False
        self.swing_timer = 0
        self.swing_duration = 500
        self.has_imp = True
        self.imp_thrown = False
        self.imp = None
    
    def start_swing(self):
        self.is_swinging = True
        self.swing_timer = 0
    
    def throw_imp(self):
        if self.has_imp and not self.imp_thrown:
            self.has_imp = False
            self.imp_thrown = True
            return True
        return False
    
    def update(self, animation_time):
        super().update(animation_time)
        
        if self.is_swinging:
            self.swing_timer += 16
            if self.swing_timer >= self.swing_duration:
                self.is_swinging = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        scale = 1.5
        
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 25 * scale, center_y - 25, 50 * scale, 60 * scale))
        pygame.draw.ellipse(surface, (80, 80, 60),
                           (center_x - 25 * scale, center_y - 25, 50 * scale, 60 * scale), 3)
        
        pygame.draw.ellipse(surface, (180, 160, 140),
                           (center_x - 18 * scale, center_y - 70, 36 * scale, 40 * scale))
        pygame.draw.ellipse(surface, (150, 130, 110),
                           (center_x - 18 * scale, center_y - 70, 36 * scale, 40 * scale), 3)
        
        eye_offset = math.sin(elapsed * 0.002) * 2
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x - 10 * scale + eye_offset, center_y - 58, 8 * scale, 10 * scale))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 8 * scale + eye_offset, center_y - 56, 4 * scale, 6 * scale))
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x + 4 * scale + eye_offset, center_y - 58, 8 * scale, 10 * scale))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 6 * scale + eye_offset, center_y - 56, 4 * scale, 6 * scale))
        
        if self.has_sign:
            sign_angle = -0.3
            if self.is_swinging:
                swing_phase = self.swing_timer / self.swing_duration
                sign_angle = -0.3 + math.sin(swing_phase * 3.14) * 1.5
            
            sign_x = center_x + 25 * scale
            sign_y = center_y - 10
            sign_length = 70
            
            pygame.draw.rect(surface, (60, 40, 20),
                            (sign_x - 3, sign_y - 20, 6, 80))
            
            pygame.draw.polygon(surface, (120, 80, 40),
                               [(sign_x - 5, sign_y - 20),
                                (sign_x + sign_length * math.cos(sign_angle),
                                 sign_y - 20 + sign_length * math.sin(sign_angle) - 5),
                                (sign_x + sign_length * math.cos(sign_angle),
                                 sign_y - 20 + sign_length * math.sin(sign_angle) + 5)])
            
            pygame.draw.polygon(surface, (80, 50, 20),
                               [(sign_x - 5, sign_y - 20),
                                (sign_x + sign_length * math.cos(sign_angle),
                                 sign_y - 20 + sign_length * math.sin(sign_angle) - 5),
                                (sign_x + sign_length * math.cos(sign_angle),
                                 sign_y - 20 + sign_length * math.sin(sign_angle) + 5)], 2)
        
        if self.has_imp:
            imp_x = center_x - 30
            imp_y = center_y - 60
            
            pygame.draw.ellipse(surface, (150, 140, 120),
                               (imp_x - 8, imp_y - 10, 16, 22))
            pygame.draw.ellipse(surface, (180, 160, 140),
                               (imp_x - 6, imp_y - 22, 12, 14))
        
        arm_swing = math.sin(self.walk_frame * 2) * 8
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 40 * scale, center_y - 10 + arm_swing, 18 * scale, 40 * scale))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x + 22 * scale, center_y - 10 - arm_swing, 18 * scale, 40 * scale))
        
        leg_swing = math.sin(self.walk_frame) * 5
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 15 * scale, center_y + 30 + leg_swing, 15 * scale, 35 * scale))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x, center_y + 30 - leg_swing, 15 * scale, 35 * scale))
        
        draw_health_bar(surface, self.x, self.y - 115, self.health, self.max_health, width=60)

class ImpZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 80
        self.max_health = 80
        self.speed = 0.5
        self.damage = 10
        self.is_thrown = False
        self.fall_timer = 0
        self.fall_duration = 600
        self.landing_height = 0
    
    def start_thrown(self, landing_height):
        self.is_thrown = True
        self.fall_timer = 0
        self.landing_height = landing_height
    
    def update(self, animation_time):
        super().update(animation_time)
        
        if self.is_thrown:
            self.fall_timer += 16
            if self.fall_timer >= self.fall_duration:
                self.is_thrown = False
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.is_thrown:
            fall_phase = self.fall_timer / self.fall_duration
            parabola_height = -4 * fall_phase * (fall_phase - 1)
            center_y -= self.landing_height * parabola_height
        
        scale = 0.6
        
        pygame.draw.ellipse(surface, (120, 120, 100),
                           (center_x - 10 * scale, center_y - 10, 20 * scale, 30 * scale))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 10 * scale, center_y - 10, 20 * scale, 30 * scale), 2)
        
        pygame.draw.ellipse(surface, (200, 180, 160),
                           (center_x - 8 * scale, center_y - 30, 16 * scale, 18 * scale))
        pygame.draw.ellipse(surface, (160, 140, 120),
                           (center_x - 8 * scale, center_y - 30, 16 * scale, 18 * scale), 2)
        
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x - 5 * scale, center_y - 26, 4 * scale, 5 * scale))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 4 * scale, center_y - 25, 2 * scale, 3 * scale))
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x + 2 * scale, center_y - 26, 4 * scale, 5 * scale))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 3 * scale, center_y - 25, 2 * scale, 3 * scale))
        
        arm_swing = math.sin(self.walk_frame * 3) * 10
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 18 * scale, center_y - 5 + arm_swing, 8 * scale, 18 * scale))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x + 10 * scale, center_y - 5 - arm_swing, 8 * scale, 18 * scale))
        
        leg_swing = math.sin(self.walk_frame * 2) * 8
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 8 * scale, center_y + 15 + leg_swing, 7 * scale, 15 * scale))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x + 1 * scale, center_y + 15 - leg_swing, 7 * scale, 15 * scale))
        
        draw_health_bar(surface, self.x, self.y - 50, self.health, self.max_health, width=25)

class BungeeZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 150
        self.max_health = 150
        self.speed = 0
        self.damage = 0
        self.rope_length = 300
        self.current_depth = 0
        self.target_depth = 150
        self.is_descending = True
        self.is_ascending = False
        self.has_grabbed = False
        self.grabbed_plant = None
        self.swing_phase = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.swing_phase += 0.05
        
        if self.is_descending:
            self.current_depth += 0.8
            if self.current_depth >= self.target_depth:
                self.current_depth = self.target_depth
                self.is_descending = False
        
        if self.is_ascending:
            self.current_depth -= 1.5
            if self.current_depth <= 0:
                self.current_depth = 0
    
    def grab_plant(self, plant):
        self.has_grabbed = True
        self.grabbed_plant = plant
        self.is_ascending = True
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = -100 + self.current_depth
        
        swing_offset = math.sin(self.swing_phase) * 5
        center_x += swing_offset
        
        pygame.draw.line(surface, (100, 80, 60),
                        (self.x, -100),
                        (center_x, center_y - 50), 2)
        pygame.draw.line(surface, (80, 60, 40),
                        (self.x, -100),
                        (center_x, center_y - 50), 1)
        
        pygame.draw.ellipse(surface, (120, 100, 80),
                           (center_x - 12, center_y - 55, 24, 15))
        
        self._draw_body_base(surface, center_x, center_y, elapsed)
        self._draw_head_base(surface, center_x, center_y, elapsed)
        
        pygame.draw.ellipse(surface, (200, 200, 50),
                           (center_x - 20, center_y - 58, 40, 20))
        pygame.draw.ellipse(surface, (180, 180, 30),
                           (center_x - 20, center_y - 58, 40, 20), 2)
        
        pygame.draw.line(surface, (150, 100, 80),
                        (center_x - 10, center_y - 40),
                        (center_x - 20, center_y - 20), 2)
        pygame.draw.line(surface, (150, 100, 80),
                        (center_x + 10, center_y - 40),
                        (center_x + 20, center_y - 20), 2)
        
        arm_swing = math.sin(self.swing_phase * 2) * 10
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x - 25, center_y - 10 + arm_swing, 12, 25))
        pygame.draw.ellipse(surface, (100, 100, 80),
                           (center_x + 13, center_y - 10 - arm_swing, 12, 25))
        
        if self.has_grabbed and self.grabbed_plant:
            pygame.draw.ellipse(surface, GREEN,
                               (center_x - 15, center_y + 35, 30, 25))
            pygame.draw.ellipse(surface, DARK_GREEN,
                               (center_x - 15, center_y + 35, 30, 25), 2)
        
        draw_health_bar(surface, self.x, center_y - 75, self.health, self.max_health)

class IceZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 250
        self.max_health = 250
        self.speed = 0.3
        self.damage = 20
        self.is_ice_immune = True
        self.frost_particles = []
    
    def apply_slow(self):
        pass
    
    def update(self, animation_time):
        super().update(animation_time)
        
        if random.random() < 0.1:
            self.frost_particles.append({
                'offset_x': random.randint(-20, 20),
                'offset_y': random.randint(-50, 30),
                'life': 30,
                'size': random.randint(2, 4)
            })
        
        for particle in self.frost_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += 0.3
            if particle['life'] <= 0:
                self.frost_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        for particle in self.frost_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 30))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*WHITE, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        ice_surface = pygame.Surface((70, 140), pygame.SRCALPHA)
        ice_surface.fill((100, 180, 255, 40))
        surface.blit(ice_surface, (center_x - 35, center_y - 70))
        
        body_color = (80, 120, 180)
        outline_color = (60, 90, 140)
        
        pygame.draw.ellipse(surface, body_color,
                           (center_x - 15, center_y - 20, 30, 45))
        pygame.draw.ellipse(surface, outline_color,
                           (center_x - 15, center_y - 20, 30, 45), 2)
        
        arm_swing = math.sin(self.walk_frame * 3) * 15
        arm_color = (70, 110, 160)
        
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 25, center_y - 10 + arm_swing, 12, 25))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x + 13, center_y - 10 - arm_swing, 12, 25))
        
        leg_swing = math.sin(self.walk_frame * 2) * 10
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 10, center_y + 20 + leg_swing, 10, 20))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x, center_y + 20 - leg_swing, 10, 20))
        
        head_color = (120, 160, 220)
        head_outline = (100, 140, 200)
        
        pygame.draw.ellipse(surface, head_color,
                           (center_x - 12, center_y - 50, 24, 28))
        pygame.draw.ellipse(surface, head_outline,
                           (center_x - 12, center_y - 50, 24, 28), 2)
        
        eye_offset = math.sin(elapsed * 0.002) * 1
        
        pygame.draw.ellipse(surface, (100, 200, 255),
                           (center_x - 8 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, (50, 100, 180),
                           (center_x - 7 + eye_offset, center_y - 44, 3, 4))
        pygame.draw.ellipse(surface, (100, 200, 255),
                           (center_x + 3 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, (50, 100, 180),
                           (center_x + 4 + eye_offset, center_y - 44, 3, 4))
        
        ice_highlight = pygame.Surface((50, 100), pygame.SRCALPHA)
        pygame.draw.ellipse(ice_highlight, (255, 255, 255, 30),
                           (10, 10, 30, 60))
        surface.blit(ice_highlight, (center_x - 25, center_y - 60))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class FireZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 250
        self.max_health = 250
        self.speed = 0.3
        self.damage = 25
        self.is_fire_immune = True
        self.fire_particles = []
    
    def take_damage(self, damage, is_fire=False):
        if is_fire:
            damage = damage // 2
        super().take_damage(damage)
    
    def update(self, animation_time):
        super().update(animation_time)
        
        for _ in range(2):
            self.fire_particles.append({
                'offset_x': random.randint(-15, 15),
                'offset_y': random.randint(-60, -10),
                'life': 20,
                'size': random.randint(3, 7),
                'speed_y': random.uniform(-1.5, -0.5),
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
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        for particle in self.fire_particles:
            px = center_x + particle['offset_x']
            py = center_y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 20))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        body_color = (180, 80, 50)
        outline_color = (140, 50, 30)
        
        pygame.draw.ellipse(surface, body_color,
                           (center_x - 15, center_y - 20, 30, 45))
        pygame.draw.ellipse(surface, outline_color,
                           (center_x - 15, center_y - 20, 30, 45), 2)
        
        arm_swing = math.sin(self.walk_frame * 3) * 15
        arm_color = (160, 70, 40)
        
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 25, center_y - 10 + arm_swing, 12, 25))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x + 13, center_y - 10 - arm_swing, 12, 25))
        
        leg_swing = math.sin(self.walk_frame * 2) * 10
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 10, center_y + 20 + leg_swing, 10, 20))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x, center_y + 20 - leg_swing, 10, 20))
        
        head_color = (200, 100, 60)
        head_outline = (160, 70, 40)
        
        pygame.draw.ellipse(surface, head_color,
                           (center_x - 12, center_y - 50, 24, 28))
        pygame.draw.ellipse(surface, head_outline,
                           (center_x - 12, center_y - 50, 24, 28), 2)
        
        eye_offset = math.sin(elapsed * 0.002) * 1
        
        pygame.draw.ellipse(surface, (255, 150, 0),
                           (center_x - 8 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, (255, 50, 0),
                           (center_x - 7 + eye_offset, center_y - 44, 3, 4))
        pygame.draw.ellipse(surface, (255, 150, 0),
                           (center_x + 3 + eye_offset, center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, (255, 50, 0),
                           (center_x + 4 + eye_offset, center_y - 44, 3, 4))
        
        mouth_color = (255, 200, 0)
        if self.is_attacking:
            pygame.draw.arc(surface, mouth_color,
                           (center_x - 8, center_y - 32, 16, 12),
                           0, 3.14, 3)
            pygame.draw.rect(surface, (255, 100, 0),
                           (center_x - 6, center_y - 28, 12, 4))
        else:
            pygame.draw.arc(surface, mouth_color,
                           (center_x - 6, center_y - 35, 12, 10),
                           0, 3.14, 2)
        
        aura_surface = pygame.Surface((80, 140), pygame.SRCALPHA)
        aura_surface.fill((255, 100, 0, 20))
        surface.blit(aura_surface, (center_x - 40, center_y - 70))
        
        draw_health_bar(surface, self.x, self.y - 65, self.health, self.max_health)

class DuckyTubeZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.4
        self.damage = 20
        self.is_aquatic = True
        self.float_phase = 0
        self.splash_particles = []
    
    def update(self, animation_time):
        super().update(animation_time)
        self.float_phase += 0.08
        
        if random.random() < 0.1:
            self.splash_particles.append({
                'offset_x': random.randint(-20, 20),
                'offset_y': random.randint(0, 10),
                'life': 20,
                'size': random.randint(2, 5)
            })
        
        for particle in self.splash_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += 0.3
            if particle['life'] <= 0:
                self.splash_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        float_offset = math.sin(self.float_phase) * 3
        
        center_x = self.x + self.animation_offset
        center_y = self.y + float_offset
        
        for particle in self.splash_particles:
            px = center_x + particle['offset_x']
            py = center_y + 30 + particle['offset_y']
            alpha = int(255 * (particle['life'] / 20))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*WATER_LIGHT_BLUE, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        water_surface = pygame.Surface((80, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(water_surface, (*WATER_BLUE, 100), (0, 10, 80, 20))
        surface.blit(water_surface, (center_x - 40, center_y + 10))
        
        pygame.draw.ellipse(surface, (255, 200, 100),
                          (center_x - 25, center_y + 15, 50, 25))
        pygame.draw.ellipse(surface, (255, 180, 50),
                          (center_x - 25, center_y + 15, 50, 25), 2)
        
        pygame.draw.circle(surface, (255, 200, 100),
                          (center_x - 35, center_y + 20), 8)
        pygame.draw.circle(surface, (255, 180, 50),
                          (center_x - 35, center_y + 20), 8, 2)
        
        pygame.draw.circle(surface, BLACK, (center_x - 38, center_y + 18), 2)
        
        body_y = center_y - 20
        body_center_y = body_y
        
        self._draw_body_base(surface, center_x, body_center_y, elapsed)
        
        head_color = (200, 180, 160)
        head_outline = (160, 140, 120)
        
        pygame.draw.ellipse(surface, head_color,
                           (center_x - 12, body_center_y - 50, 24, 28))
        pygame.draw.ellipse(surface, head_outline,
                           (center_x - 12, body_center_y - 50, 24, 28), 2)
        
        eye_offset = math.sin(elapsed * 0.002) * 1
        
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x - 8 + eye_offset, body_center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 7 + eye_offset, body_center_y - 44, 3, 4))
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x + 3 + eye_offset, body_center_y - 45, 5, 6))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 4 + eye_offset, body_center_y - 44, 3, 4))
        
        pygame.draw.polygon(surface, (60, 60, 80),
                           [(center_x - 15, body_center_y - 45),
                            (center_x, body_center_y - 65),
                            (center_x + 15, body_center_y - 45)])
        
        if self.is_attacking:
            pygame.draw.arc(surface, BROWN,
                           (center_x - 8, body_center_y - 32, 16, 12),
                           0, 3.14, 3)
            pygame.draw.rect(surface, BROWN,
                           (center_x - 6, body_center_y - 28, 12, 4))
        else:
            pygame.draw.arc(surface, BROWN,
                           (center_x - 6, body_center_y - 35, 12, 10),
                           0, 3.14, 2)
        
        draw_health_bar(surface, self.x, body_center_y - 75, self.health, self.max_health)

class SnorkelZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.35
        self.damage = 20
        self.is_aquatic = True
        self.is_submerged = True
        self.submerge_timer = 0
        self.submerge_interval = 5000
        self.snorkel_phase = 0
        self.bubble_particles = []
    
    def update(self, animation_time):
        super().update(animation_time)
        self.submerge_timer += 16
        self.snorkel_phase += 0.05
        
        if self.submerge_timer >= self.submerge_interval:
            self.is_submerged = not self.is_submerged
            self.submerge_timer = 0
        
        if self.is_submerged and random.random() < 0.05:
            self.bubble_particles.append({
                'offset_x': random.randint(-15, 15),
                'offset_y': random.randint(-30, 0),
                'life': 30,
                'size': random.randint(2, 5)
            })
        
        for particle in self.bubble_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] -= 0.8
            particle['offset_x'] += random.uniform(-0.2, 0.2)
            if particle['life'] <= 0:
                self.bubble_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        snorkel_sway = math.sin(self.snorkel_phase) * 2
        
        pygame.draw.rect(surface, (100, 80, 60),
                        (center_x + snorkel_sway, center_y - 60, 4, 80))
        
        pygame.draw.ellipse(surface, (150, 120, 90),
                          (center_x - 5 + snorkel_sway, center_y - 65, 14, 10))
        
        if self.is_submerged:
            for particle in self.bubble_particles:
                px = center_x + particle['offset_x']
                py = center_y + particle['offset_y']
                alpha = int(255 * (particle['life'] / 30))
                size = particle['size']
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 255, 255, alpha), (size, size), size, 1)
                surface.blit(s, (px - size, py - size))
            
            water_surface = pygame.Surface((80, 100), pygame.SRCALPHA)
            pygame.draw.ellipse(water_surface, (*WATER_BLUE, 150), (0, 30, 80, 70))
            surface.blit(water_surface, (center_x - 40, center_y - 20))
            
            draw_health_bar(surface, self.x, self.y - 35, self.health, self.max_health)
        else:
            self._draw_body_base(surface, center_x, center_y, elapsed)
            self._draw_head_base(surface, center_x, center_y, elapsed)
            
            pygame.draw.polygon(surface, (60, 60, 80),
                               [(center_x - 15, center_y - 45),
                                (center_x, center_y - 65),
                                (center_x + 15, center_y - 45)])
            
            draw_health_bar(surface, self.x, self.y - 75, self.health, self.max_health)

class DolphinRiderZombie(Zombie):
    def __init__(self, x, y, row, animation_time):
        super().__init__(x, y, row, animation_time)
        self.health = 200
        self.max_health = 200
        self.speed = 0.5
        self.damage = 20
        self.is_aquatic = True
        self.can_jump_over_plants = True
        self.dolphin_phase = 0
        self.is_jumping = False
        self.jump_timer = 0
        self.jump_duration = 800
        self.jump_height = 60
        self.splash_particles = []
    
    def start_jump(self):
        self.is_jumping = True
        self.jump_timer = 0
    
    def update(self, animation_time):
        super().update(animation_time)
        self.dolphin_phase += 0.1
        
        if self.is_jumping:
            self.jump_timer += 16
            if self.jump_timer >= self.jump_duration:
                self.is_jumping = False
        
        if random.random() < 0.08:
            self.splash_particles.append({
                'offset_x': random.randint(-25, 25),
                'offset_y': random.randint(-5, 15),
                'life': 25,
                'size': random.randint(2, 6)
            })
        
        for particle in self.splash_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] += 0.4
            if particle['life'] <= 0:
                self.splash_particles.remove(particle)
    
    def draw(self, surface, animation_time):
        elapsed = animation_time - self.start_time
        
        center_x = self.x + self.animation_offset
        center_y = self.y
        
        if self.is_jumping:
            jump_phase = self.jump_timer / self.jump_duration
            parabola_height = -4 * jump_phase * (jump_phase - 1)
            center_y -= self.jump_height * parabola_height
        
        for particle in self.splash_particles:
            px = center_x - 40 + particle['offset_x']
            py = center_y + 25 + particle['offset_y']
            alpha = int(255 * (particle['life'] / 25))
            size = particle['size']
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*WATER_LIGHT_BLUE, alpha), (size, size), size)
            surface.blit(s, (px - size, py - size))
        
        dolphin_center_y = center_y + 10
        
        pygame.draw.ellipse(surface, (50, 150, 200),
                          (center_x - 35, dolphin_center_y - 10, 70, 35))
        pygame.draw.ellipse(surface, (30, 100, 150),
                          (center_x - 35, dolphin_center_y - 10, 70, 35), 2)
        
        pygame.draw.polygon(surface, (50, 150, 200), [
            (center_x - 10, dolphin_center_y + 15),
            (center_x - 25, dolphin_center_y + 35),
            (center_x + 5, dolphin_center_y + 25),
        ])
        pygame.draw.polygon(surface, (30, 100, 150), [
            (center_x - 10, dolphin_center_y + 15),
            (center_x - 25, dolphin_center_y + 35),
            (center_x + 5, dolphin_center_y + 25),
        ], 1)
        
        pygame.draw.ellipse(surface, (50, 150, 200),
                          (center_x - 30, dolphin_center_y + 20, 60, 15))
        
        head_x = center_x + 30
        pygame.draw.ellipse(surface, (50, 150, 200),
                          (head_x - 10, dolphin_center_y - 15, 25, 20))
        pygame.draw.ellipse(surface, (30, 100, 150),
                          (head_x - 10, dolphin_center_y - 15, 25, 20), 2)
        
        pygame.draw.ellipse(surface, (180, 180, 180),
                          (head_x + 10, dolphin_center_y - 8, 15, 10))
        
        pygame.draw.circle(surface, BLACK, (head_x + 5, dolphin_center_y - 12), 3)
        pygame.draw.circle(surface, WHITE, (head_x + 4, dolphin_center_y - 13), 1)
        
        rider_y = center_y - 40
        
        body_color = (120, 120, 100)
        outline_color = (80, 80, 60)
        
        pygame.draw.ellipse(surface, body_color,
                           (center_x - 12, rider_y - 10, 24, 35))
        pygame.draw.ellipse(surface, outline_color,
                           (center_x - 12, rider_y - 10, 24, 35), 2)
        
        arm_swing = math.sin(self.walk_frame * 3) * 15
        arm_color = (100, 100, 80)
        
        pygame.draw.ellipse(surface, arm_color,
                           (center_x - 22, rider_y + arm_swing, 12, 25))
        pygame.draw.ellipse(surface, arm_color,
                           (center_x + 10, rider_y - arm_swing, 12, 25))
        
        head_color = (200, 180, 160)
        head_outline = (160, 140, 120)
        
        pygame.draw.ellipse(surface, head_color,
                           (center_x - 10, rider_y - 40, 20, 24))
        pygame.draw.ellipse(surface, head_outline,
                           (center_x - 10, rider_y - 40, 20, 24), 2)
        
        eye_offset = math.sin(elapsed * 0.002) * 1
        
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x - 6 + eye_offset, rider_y - 35, 4, 5))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x - 5 + eye_offset, rider_y - 34, 2, 3))
        pygame.draw.ellipse(surface, YELLOW,
                           (center_x + 4 + eye_offset, rider_y - 35, 4, 5))
        pygame.draw.ellipse(surface, BLACK,
                           (center_x + 5 + eye_offset, rider_y - 34, 2, 3))
        
        pygame.draw.polygon(surface, (60, 60, 80),
                           [(center_x - 12, rider_y - 38),
                            (center_x, rider_y - 58),
                            (center_x + 12, rider_y - 38)])
        
        draw_health_bar(surface, self.x, rider_y - 65, self.health, self.max_health)
