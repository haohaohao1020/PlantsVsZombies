import pygame
import math
import random
from config import *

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

class StunEffect(Effect):
    def __init__(self, x, y, start_time, duration=1000):
        super().__init__(x, y, start_time)
        self.duration = duration
        self.stars = []
        
        for i in range(5):
            angle = (i / 5) * 360
            self.stars.append({
                'angle': angle,
                'orbit_radius': 20,
                'size': 4,
                'rot_offset': random.uniform(0, 360)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for star in self.stars:
            star['angle'] += 3
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        if progress > 0.7:
            alpha = int(255 * (1 - (progress - 0.7) / 0.3))
        else:
            alpha = 255
        
        for star in self.stars:
            rad = math.radians(star['angle'] + star['rot_offset'])
            px = self.x + math.cos(rad) * star['orbit_radius']
            py = self.y - 40 + math.sin(rad) * 10
            
            s = pygame.Surface((star['size'] * 2, star['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*YELLOW, alpha), (star['size'], star['size']), star['size'])
            surface.blit(s, (int(px - star['size']), int(py - star['size'])))
        
        butter_x = self.x
        butter_y = self.y - 20 + math.sin(elapsed * 0.005) * 3
        
        pygame.draw.ellipse(surface, (255, 255, 150), (butter_x - 15, butter_y - 12, 30, 24))
        pygame.draw.ellipse(surface, YELLOW, (butter_x - 15, butter_y - 12, 30, 24), 2)
        pygame.draw.rect(surface, (255, 255, 200), (butter_x - 10, butter_y - 18, 20, 8))

class BurnEffect(Effect):
    def __init__(self, x, y, start_time, duration=2000):
        super().__init__(x, y, start_time)
        self.duration = duration
        self.fire_particles = []
        self.last_particle_time = start_time
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        if current_time - self.last_particle_time > 50:
            self.fire_particles.append({
                'offset_x': random.randint(-15, 15),
                'offset_y': random.randint(0, 20),
                'size': random.randint(3, 6),
                'life': 30,
                'color': random.choice([RED, ORANGE, YELLOW])
            })
            self.last_particle_time = current_time
        
        for particle in self.fire_particles[:]:
            particle['life'] -= 1
            particle['offset_y'] -= 1
            if particle['life'] <= 0:
                self.fire_particles.remove(particle)
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for particle in self.fire_particles:
            px = self.x + particle['offset_x']
            py = self.y + particle['offset_y']
            alpha = int(255 * (particle['life'] / 30))
            size = particle['size']
            
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))

class SplashEffect(Effect):
    def __init__(self, x, y, start_time, is_winter=False):
        super().__init__(x, y, start_time)
        self.duration = 400
        self.is_winter = is_winter
        self.splash_particles = []
        
        for i in range(12):
            angle = (i / 12) * 360
            self.splash_particles.append({
                'angle': angle,
                'speed': random.uniform(2, 5),
                'distance': 0,
                'size': random.randint(3, 6),
                'color': CYAN if is_winter else (100, 200, 100)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for particle in self.splash_particles:
            particle['distance'] += particle['speed']
            particle['speed'] *= 0.9
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for particle in self.splash_particles:
            rad = math.radians(particle['angle'])
            px = self.x + math.cos(rad) * particle['distance']
            py = self.y + math.sin(rad) * particle['distance']
            
            alpha = max(0, int(255 * (1 - progress)))
            size = int(particle['size'] * (1 - progress * 0.5))
            
            if size > 0:
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
                surface.blit(s, (int(px - size), int(py - size)))

class SummonEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 800
        self.rings = []
        
        for i in range(3):
            self.rings.append({
                'delay': i * 100,
                'start_radius': 10,
                'end_radius': 50 + i * 20
            })
    
    def update(self, current_time):
        pass
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        
        for i, ring in enumerate(self.rings):
            if elapsed > ring['delay']:
                ring_progress = min(1.0, (elapsed - ring['delay']) / (self.duration - ring['delay']))
                current_radius = ring['start_radius'] + (ring['end_radius'] - ring['start_radius']) * ring_progress
                alpha = int(255 * (1 - ring_progress))
                
                if alpha > 0:
                    pygame.draw.circle(surface, (*PURPLE, alpha), 
                                    (int(self.x), int(self.y)), int(current_radius), 3)

class CrushEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 600
        self.debris = []
        
        for i in range(20):
            angle = random.uniform(0, 180)
            speed = random.uniform(2, 6)
            self.debris.append({
                'pos_x': x + random.randint(-30, 30),
                'pos_y': y + random.randint(-20, 10),
                'speed_x': math.cos(math.radians(angle)) * speed,
                'speed_y': -math.sin(math.radians(angle)) * speed - 3,
                'size': random.randint(4, 10),
                'color': random.choice([BROWN, DARK_BROWN, GREEN, DARK_GREEN])
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for d in self.debris:
            d['pos_x'] += d['speed_x']
            d['pos_y'] += d['speed_y']
            d['speed_y'] += 0.2
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for d in self.debris:
            alpha = max(0, int(255 * (1 - progress)))
            size = int(d['size'] * (1 - progress * 0.3))
            
            if size > 0:
                s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.rect(s, (*d['color'], alpha), (0, 0, size, size))
                surface.blit(s, (int(d['pos_x']), int(d['pos_y'])))

class SpikeDamageEffect(Effect):
    def __init__(self, x, y, start_time, is_steel=False):
        super().__init__(x, y, start_time)
        self.duration = 300
        self.is_steel = is_steel
        self.sparks = []
        
        for i in range(5):
            angle = random.uniform(-60, 60)
            speed = random.uniform(1, 3)
            self.sparks.append({
                'offset_x': random.randint(-15, 15),
                'offset_y': 0,
                'speed_x': math.cos(math.radians(angle)) * speed,
                'speed_y': -math.sin(math.radians(angle)) * speed - 1,
                'size': random.randint(2, 4),
                'color': GOLD if is_steel else (150, 150, 150)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for spark in self.sparks:
            spark['offset_x'] += spark['speed_x']
            spark['offset_y'] += spark['speed_y']
            spark['speed_y'] += 0.1
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for spark in self.sparks:
            px = self.x + spark['offset_x']
            py = self.y + spark['offset_y']
            alpha = max(0, int(255 * (1 - progress)))
            size = spark['size']
            
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*spark['color'], alpha), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))

class ChompEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 500
        self.bite_marks = []
        self.splatter = []
        
        for i in range(8):
            angle = random.uniform(0, 360)
            speed = random.uniform(1, 4)
            self.splatter.append({
                'pos_x': x,
                'pos_y': y,
                'speed_x': math.cos(math.radians(angle)) * speed,
                'speed_y': math.sin(math.radians(angle)) * speed,
                'size': random.randint(3, 6),
                'color': random.choice([RED, DARK_GRAY, BROWN])
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for s in self.splatter:
            s['pos_x'] += s['speed_x']
            s['pos_y'] += s['speed_y']
            s['speed_y'] += 0.1
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for s in self.splatter:
            alpha = max(0, int(255 * (1 - progress)))
            size = int(s['size'] * (1 - progress * 0.5))
            
            if size > 0:
                s_rect = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(s_rect, (*s['color'], alpha), (size, size), size)
                surface.blit(s_rect, (int(s['pos_x'] - size), int(s['pos_y'] - size)))

class CoffeeBeanEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 600
        self.wake_rings = []
        
        for i in range(4):
            self.wake_rings.append({
                'delay': i * 80,
                'color': random.choice([YELLOW, GOLD, ORANGE])
            })
    
    def update(self, current_time):
        pass
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        
        for i, ring in enumerate(self.wake_rings):
            if elapsed > ring['delay']:
                ring_progress = min(1.0, (elapsed - ring['delay']) / (self.duration - ring['delay']))
                current_radius = 10 + 50 * ring_progress
                alpha = int(255 * (1 - ring_progress))
                
                if alpha > 0:
                    pygame.draw.circle(surface, (*ring['color'], alpha), 
                                    (int(self.x), int(self.y)), int(current_radius), 2)

class PlanternEffect(Effect):
    def __init__(self, x, y, start_time, radius=150):
        super().__init__(x, y, start_time)
        self.duration = float('inf')
        self.radius = radius
        self.pulse_time = 0
    
    def update(self, current_time):
        self.pulse_time += 0.05
    
    def is_finished(self):
        return False
    
    def draw(self, surface, current_time):
        pulse = 0.8 + math.sin(self.pulse_time) * 0.2
        current_radius = int(self.radius * pulse)
        
        s = pygame.Surface((current_radius * 2, current_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*YELLOW, 40), (current_radius, current_radius), current_radius)
        surface.blit(s, (int(self.x - current_radius), int(self.y - current_radius)))

class BloverEffect(Effect):
    def __init__(self, start_time, direction=1):
        super().__init__(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, start_time)
        self.duration = 800
        self.direction = direction
        self.wind_lines = []
        
        for i in range(30):
            self.wind_lines.append({
                'y': random.randint(0, SCREEN_HEIGHT),
                'speed': random.uniform(5, 15),
                'length': random.randint(20, 80),
                'offset': random.randint(0, SCREEN_WIDTH)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for line in self.wind_lines:
            line['offset'] += line['speed'] * self.direction
            if line['offset'] > SCREEN_WIDTH:
                line['offset'] = -line['length']
            elif line['offset'] < -line['length']:
                line['offset'] = SCREEN_WIDTH
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for line in self.wind_lines:
            alpha = int(255 * (1 - progress) * 0.6)
            start_x = line['offset']
            end_x = line['offset'] + line['length']
            
            pygame.draw.line(surface, (*WHITE, alpha), 
                           (start_x, line['y']), (end_x, line['y']), 2)

class DigEffect(Effect):
    def __init__(self, x, y, start_time):
        super().__init__(x, y, start_time)
        self.duration = 500
        self.dirt_particles = []
        
        for i in range(15):
            self.dirt_particles.append({
                'offset_x': random.randint(-20, 20),
                'offset_y': random.randint(-10, 10),
                'speed_y': random.uniform(-3, -1),
                'size': random.randint(3, 7),
                'color': random.choice([BROWN, DARK_BROWN, (100, 60, 30)])
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for particle in self.dirt_particles:
            particle['offset_y'] += particle['speed_y']
            particle['speed_y'] += 0.15
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        for particle in self.dirt_particles:
            px = self.x + particle['offset_x']
            py = self.y + particle['offset_y']
            alpha = max(0, int(255 * (1 - progress)))
            size = particle['size']
            
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle['color'], alpha), (size, size), size)
            surface.blit(s, (int(px - size), int(py - size)))

class BungeeEffect(Effect):
    def __init__(self, x, y, start_time, is_going_down=True):
        super().__init__(x, y, start_time)
        self.duration = 600
        self.is_going_down = is_going_down
        self.rope_segments = []
        
        for i in range(20):
            self.rope_segments.append({
                'offset_y': i * 10,
                'wobble': random.uniform(-2, 2)
            })
    
    def update(self, current_time):
        elapsed = current_time - self.start_time
        
        for segment in self.rope_segments:
            segment['wobble'] = math.sin(elapsed * 0.01 + segment['offset_y'] * 0.05) * 5
    
    def is_finished(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return elapsed >= self.duration
    
    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        progress = min(1.0, elapsed / self.duration)
        
        rope_color = BLACK
        alpha = int(255 * (1 - progress)) if not self.is_going_down else 255
        
        for i, segment in enumerate(self.rope_segments[:-1]):
            next_segment = self.rope_segments[i + 1]
            start_x = self.x + segment['wobble']
            start_y = self.y - 200 + segment['offset_y']
            end_x = self.x + next_segment['wobble']
            end_y = self.y - 200 + next_segment['offset_y']
            
            pygame.draw.line(surface, rope_color, (start_x, start_y), (end_x, end_y), 3)
        
        pygame.draw.circle(surface, DARK_GRAY, (self.x, self.y), 15)
