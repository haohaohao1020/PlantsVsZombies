import pygame
import sys
import random
import time
from constants import *
from plants import Sunflower, Peashooter, Wallnut, CherryBomb, SnowPea
from zombies import NormalZombie, ConeZombie, BucketZombie
from bullets import PeaBullet, SnowPeaBullet
from suns import Sun
from effects import ExplosionEffect, DeathEffect
from ui import draw_text, draw_button

class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    PAUSED = 'paused'
    VICTORY = 'victory'
    DEFEAT = 'defeat'

class PlantVsZombies:
    def __init__(self):
        pygame.init()
        init_fonts()
        
        global FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_TITLE
        import constants
        FONT_SMALL = constants.FONT_SMALL
        FONT_MEDIUM = constants.FONT_MEDIUM
        FONT_LARGE = constants.FONT_LARGE
        FONT_TITLE = constants.FONT_TITLE
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Plants vs. Zombies")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GameState.MENU
        
        self.plants = []
        self.zombies = []
        self.bullets = []
        self.suns = []
        self.effects = []
        
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        self.sun_count = 100
        self.score = 0
        self.current_wave = 1
        self.selected_plant = None
        
        self.plant_cooldowns = {plant_type: 0 for plant_type in PLANT_COSTS.keys()}
        
        self.last_sun_spawn = pygame.time.get_ticks()
        self.last_wave_time = pygame.time.get_ticks()
        self.wave_zombies_spawned = 0
        self.total_zombies_in_wave = 0
        self.wave_started = False
        
        self.animation_time = 0
        
        self.lawn_mowers = [True] * GRID_ROWS
        
        self._init_wave()
    
    def _init_wave(self):
        if self.current_wave <= TOTAL_WAVES:
            config = WAVE_CONFIG[self.current_wave - 1]
            self.total_zombies_in_wave = sum(z['count'] for z in config['zombies'])
            self.wave_zombies_spawned = 0
            self.wave_started = True
            self.last_wave_time = pygame.time.get_ticks()
    
    def get_cell_from_pos(self, pos):
        x, y = pos
        col = (x - GRID_OFFSET_X) // CELL_WIDTH
        row = (y - GRID_OFFSET_Y) // CELL_HEIGHT
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return (row, col)
        return None
    
    def get_cell_center(self, row, col):
        x = GRID_OFFSET_X + col * CELL_WIDTH + CELL_WIDTH // 2
        y = GRID_OFFSET_Y + row * CELL_HEIGHT + CELL_HEIGHT // 2
        return (x, y)
    
    def spawn_sun(self, x=None, y=None):
        if x is None:
            x = random.randint(GRID_OFFSET_X, GRID_OFFSET_X + GRID_COLS * CELL_WIDTH)
            y = -50
        sun = Sun(x, y, self.animation_time)
        self.suns.append(sun)
    
    def spawn_zombie(self, zombie_type='normal'):
        row = random.randint(0, GRID_ROWS - 1)
        x = SCREEN_WIDTH + 50
        y = GRID_OFFSET_Y + row * CELL_HEIGHT + CELL_HEIGHT // 2
        
        if zombie_type == 'normal':
            zombie = NormalZombie(x, y, row, self.animation_time)
        elif zombie_type == 'cone':
            zombie = ConeZombie(x, y, row, self.animation_time)
        elif zombie_type == 'bucket':
            zombie = BucketZombie(x, y, row, self.animation_time)
        else:
            zombie = NormalZombie(x, y, row, self.animation_time)
        
        self.zombies.append(zombie)
    
    def update_wave(self):
        if not self.wave_started or self.current_wave > TOTAL_WAVES:
            return
        
        current_time = pygame.time.get_ticks()
        config = WAVE_CONFIG[self.current_wave - 1]
        
        if self.wave_zombies_spawned < self.total_zombies_in_wave:
            if current_time - self.last_wave_time > config['interval']:
                zombie_types = []
                for z_config in config['zombies']:
                    zombie_types.extend([z_config['type']] * z_config['count'])
                
                if self.wave_zombies_spawned < len(zombie_types):
                    zombie_type = zombie_types[self.wave_zombies_spawned]
                    self.spawn_zombie(zombie_type)
                    self.wave_zombies_spawned += 1
                    self.last_wave_time = current_time
        
        if (self.wave_zombies_spawned >= self.total_zombies_in_wave and 
            len(self.zombies) == 0):
            if self.current_wave < TOTAL_WAVES:
                self.current_wave += 1
                self._init_wave()
            else:
                self.state = GameState.VICTORY
    
    def check_collisions(self):
        for bullet in self.bullets[:]:
            for zombie in self.zombies[:]:
                if zombie.row == bullet.row:
                    if abs(bullet.x - zombie.x) < 40:
                        zombie.take_damage(bullet.damage)
                        if isinstance(bullet, SnowPeaBullet):
                            zombie.apply_slow()
                        self.bullets.remove(bullet)
                        break
        
        for zombie in self.zombies[:]:
            for plant in self.plants[:]:
                if zombie.row == plant.row:
                    if abs(zombie.x - plant.x) < 50:
                        zombie.is_attacking = True
                        zombie.attacking_plant = plant
                        if zombie.attack_cooldown <= 0:
                            plant.take_damage(zombie.damage)
                            zombie.attack_cooldown = 60
                        break
            else:
                zombie.is_attacking = False
                zombie.attacking_plant = None
        
        for plant in self.plants[:]:
            if plant.health <= 0:
                row, col = plant.row, plant.col
                self.grid[row][col] = None
                self.plants.remove(plant)
        
        for zombie in self.zombies[:]:
            if zombie.health <= 0:
                self.effects.append(DeathEffect(zombie.x, zombie.y, self.animation_time))
                self.zombies.remove(zombie)
                self.score += 100
        
        for zombie in self.zombies[:]:
            if zombie.x < GRID_OFFSET_X - 20:
                if self.lawn_mowers[zombie.row]:
                    self.lawn_mowers[zombie.row] = False
                    for z in self.zombies[:]:
                        if z.row == zombie.row:
                            z.take_damage(10000)
                else:
                    self.state = GameState.DEFEAT
    
    def update(self):
        current_time = pygame.time.get_ticks()
        dt = self.clock.get_time()
        self.animation_time += dt
        
        if current_time - self.last_sun_spawn > SUN_SPAWN_INTERVAL:
            self.spawn_sun()
            self.last_sun_spawn = current_time
        
        for plant_type in self.plant_cooldowns:
            if self.plant_cooldowns[plant_type] > 0:
                self.plant_cooldowns[plant_type] -= dt
        
        for sun in self.suns[:]:
            sun.update()
            if sun.y > SCREEN_HEIGHT + 50:
                self.suns.remove(sun)
        
        for plant in self.plants[:]:
            plant.update(self.animation_time)
            if isinstance(plant, Sunflower):
                if plant.can_produce_sun():
                    x, y = plant.x + random.randint(-20, 20), plant.y - 30
                    self.spawn_sun(x, y)
                    plant.reset_sun_timer()
            elif isinstance(plant, (Peashooter, SnowPea)):
                has_zombie_in_row = any(z.row == plant.row and z.x > plant.x for z in self.zombies)
                if has_zombie_in_row and plant.can_shoot():
                    if isinstance(plant, Peashooter):
                        bullet = PeaBullet(plant.x + 30, plant.y, plant.row)
                    else:
                        bullet = SnowPeaBullet(plant.x + 30, plant.y, plant.row)
                    self.bullets.append(bullet)
                    plant.reset_shoot_timer()
            elif isinstance(plant, CherryBomb):
                if plant.should_explode():
                    self.effects.append(ExplosionEffect(plant.x, plant.y, self.animation_time))
                    bomb_row, bomb_col = plant.row, plant.col
                    for zombie in self.zombies[:]:
                        z_row = zombie.row
                        z_col = (zombie.x - GRID_OFFSET_X) // CELL_WIDTH
                        if (bomb_row - 1 <= z_row <= bomb_row + 1 and 
                            bomb_col - 1 <= z_col <= bomb_col + 1):
                            zombie.take_damage(1800)
                    row, col = plant.row, plant.col
                    self.grid[row][col] = None
                    self.plants.remove(plant)
        
        for zombie in self.zombies[:]:
            zombie.update(self.animation_time)
        
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.x > SCREEN_WIDTH:
                self.bullets.remove(bullet)
        
        for effect in self.effects[:]:
            effect.update(self.animation_time)
            if effect.is_finished():
                self.effects.remove(effect)
        
        self.check_collisions()
        
        self.update_wave()
    
    def draw_lawn(self):
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = GRID_OFFSET_X + col * CELL_WIDTH
                y = GRID_OFFSET_Y + row * CELL_HEIGHT
                
                if (row + col) % 2 == 0:
                    color = GRASS_GREEN
                else:
                    color = GRASS_DARK
                
                pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                pygame.draw.rect(self.screen, DARK_GREEN, (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
        
        house_rect = pygame.Rect(20, GRID_OFFSET_Y, HOUSE_WIDTH, GRID_ROWS * CELL_HEIGHT)
        pygame.draw.rect(self.screen, (210, 180, 140), house_rect)
        pygame.draw.rect(self.screen, BROWN, house_rect, 3)
        
        door_x = 50
        door_y = GRID_OFFSET_Y + GRID_ROWS * CELL_HEIGHT // 2 - 40
        pygame.draw.rect(self.screen, BROWN, (door_x, door_y, 40, 80))
        pygame.draw.circle(self.screen, YELLOW, (door_x + 35, door_y + 40), 4)
        
        for i in range(3):
            window_x = 30 + i * 25
            window_y = GRID_OFFSET_Y + 30
            pygame.draw.rect(self.screen, (135, 206, 235), (window_x, window_y, 20, 25))
            pygame.draw.rect(self.screen, BROWN, (window_x, window_y, 20, 25), 2)
        
        for row in range(GRID_ROWS):
            if self.lawn_mowers[row]:
                mower_x = GRID_OFFSET_X - 40
                mower_y = GRID_OFFSET_Y + row * CELL_HEIGHT + CELL_HEIGHT // 2
                
                pygame.draw.rect(self.screen, DARK_GRAY, 
                                (mower_x - 15, mower_y - 10, 30, 25), border_radius=3)
                pygame.draw.rect(self.screen, RED, 
                                (mower_x - 12, mower_y - 7, 24, 8))
                pygame.draw.rect(self.screen, GRAY, 
                                (mower_x - 12, mower_y + 2, 24, 13))
                
                pygame.draw.circle(self.screen, BLACK, (mower_x - 8, mower_y + 18), 4)
                pygame.draw.circle(self.screen, BLACK, (mower_x + 8, mower_y + 18), 4)
                
                pygame.draw.rect(self.screen, YELLOW, 
                                (mower_x + 12, mower_y - 15, 5, 25))
    
    def draw_plant_selector(self):
        selector_y = 10
        selector_height = 60
        
        start_x = 200
        spacing = 90
        
        pygame.draw.rect(self.screen, (80, 50, 20), (180, selector_y, 500, selector_height), border_radius=5)
        pygame.draw.rect(self.screen, (120, 80, 30), (182, selector_y + 2, 496, selector_height - 4), border_radius=3)
        
        sun_panel = pygame.Rect(20, selector_y, 150, selector_height)
        pygame.draw.rect(self.screen, (80, 50, 20), sun_panel, border_radius=5)
        pygame.draw.rect(self.screen, (255, 215, 0), sun_panel, 2, border_radius=5)
        
        pygame.draw.circle(self.screen, SUN_YELLOW, (50, selector_y + 30), 15)
        pygame.draw.circle(self.screen, SUN_ORANGE, (50, selector_y + 30), 12)
        draw_text(self.screen, str(self.sun_count), (75, selector_y + 20), WHITE, FONT_MEDIUM)
        
        plant_types = ['sunflower', 'peashooter', 'wallnut', 'cherrybomb', 'snowpea']
        
        for i, plant_type in enumerate(plant_types):
            x = start_x + i * spacing
            rect = pygame.Rect(x, selector_y + 5, 70, 50)
            
            is_selected = self.selected_plant == plant_type
            cooldown = self.plant_cooldowns.get(plant_type, 0)
            can_afford = self.sun_count >= PLANT_COSTS[plant_type]
            on_cooldown = cooldown > 0
            
            if is_selected:
                pygame.draw.rect(self.screen, YELLOW, rect, border_radius=3)
            elif not can_afford or on_cooldown:
                pygame.draw.rect(self.screen, DARK_GRAY, rect, border_radius=3)
            else:
                pygame.draw.rect(self.screen, (200, 200, 200), rect, border_radius=3)
            
            preview_x = x + 35
            preview_y = selector_y + 25
            
            if plant_type == 'sunflower':
                self.draw_sunflower_preview(preview_x, preview_y)
            elif plant_type == 'peashooter':
                self.draw_peashooter_preview(preview_x, preview_y)
            elif plant_type == 'wallnut':
                self.draw_wallnut_preview(preview_x, preview_y)
            elif plant_type == 'cherrybomb':
                self.draw_cherrybomb_preview(preview_x, preview_y)
            elif plant_type == 'snowpea':
                self.draw_snowpea_preview(preview_x, preview_y)
            
            cost_color = RED if not can_afford else WHITE
            draw_text(self.screen, str(PLANT_COSTS[plant_type]), (x + 25, selector_y + 48), cost_color, FONT_SMALL)
            
            if on_cooldown:
                cooldown_ratio = cooldown / PLANT_COOLDOWNS[plant_type]
                cooldown_height = int(50 * cooldown_ratio)
                s = pygame.Surface((70, cooldown_height))
                s.set_alpha(128)
                s.fill(BLACK)
                self.screen.blit(s, (x, selector_y + 5 + 50 - cooldown_height))
        
        shovel_x = start_x + 5 * spacing
        shovel_rect = pygame.Rect(shovel_x, selector_y + 5, 70, 50)
        
        is_shovel_selected = self.selected_plant == 'shovel'
        
        if is_shovel_selected:
            pygame.draw.rect(self.screen, YELLOW, shovel_rect, border_radius=3)
        else:
            pygame.draw.rect(self.screen, (200, 200, 200), shovel_rect, border_radius=3)
        
        shovel_preview_x = shovel_x + 35
        shovel_preview_y = selector_y + 25
        self.draw_shovel_preview(shovel_preview_x, shovel_preview_y)
        
        draw_text(self.screen, "Shovel", (shovel_x + 12, selector_y + 48), WHITE, FONT_SMALL)
    
    def draw_shovel_preview(self, x, y):
        pygame.draw.rect(self.screen, BROWN, (x - 3, y - 5, 6, 20))
        pygame.draw.rect(self.screen, (150, 150, 150), (x - 10, y - 18, 20, 15))
        pygame.draw.rect(self.screen, (100, 100, 100), (x - 10, y - 18, 20, 15), 1)
    
    def draw_sunflower_preview(self, x, y):
        for angle in range(0, 360, 45):
            import math
            rad = math.radians(angle)
            petal_x = x + math.cos(rad) * 10
            petal_y = y - 5 + math.sin(rad) * 10
            pygame.draw.ellipse(self.screen, YELLOW, (petal_x - 5, petal_y - 5, 10, 10))
        pygame.draw.circle(self.screen, ORANGE, (x, y - 5), 6)
        pygame.draw.rect(self.screen, GREEN, (x - 2, y + 5, 4, 10))
    
    def draw_peashooter_preview(self, x, y):
        pygame.draw.circle(self.screen, GREEN, (x, y - 5), 12)
        pygame.draw.ellipse(self.screen, DARK_GREEN, (x + 5, y - 10, 18, 12))
        pygame.draw.circle(self.screen, BLACK, (x + 20, y - 4), 4)
        pygame.draw.rect(self.screen, GREEN, (x - 3, y + 5, 6, 10))
    
    def draw_wallnut_preview(self, x, y):
        pygame.draw.ellipse(self.screen, BROWN, (x - 12, y - 10, 24, 25))
        pygame.draw.arc(self.screen, DARK_BROWN, (x - 8, y - 5, 16, 15), 0, 3.14, 2)
        pygame.draw.arc(self.screen, DARK_BROWN, (x - 6, y, 12, 10), 0, 3.14, 1)
    
    def draw_cherrybomb_preview(self, x, y):
        pygame.draw.circle(self.screen, RED, (x - 5, y - 3), 8)
        pygame.draw.circle(self.screen, RED, (x + 5, y - 3), 8)
        pygame.draw.circle(self.screen, (200, 0, 0), (x, y + 2), 6)
        pygame.draw.rect(self.screen, GREEN, (x - 2, y - 15, 4, 10))
    
    def draw_snowpea_preview(self, x, y):
        pygame.draw.circle(self.screen, CYAN, (x, y - 5), 12)
        pygame.draw.ellipse(self.screen, BLUE, (x + 5, y - 10, 18, 12))
        pygame.draw.circle(self.screen, WHITE, (x + 20, y - 4), 4)
        pygame.draw.rect(self.screen, CYAN, (x - 3, y + 5, 6, 10))
    
    def draw_game_info(self):
        info_x = 700
        info_y = 15
        
        draw_text(self.screen, f"Wave: {self.current_wave}/{TOTAL_WAVES}", (info_x, info_y), WHITE, FONT_MEDIUM)
        draw_text(self.screen, f"Score: {self.score}", (info_x, info_y + 30), YELLOW, FONT_MEDIUM)
        
        pause_rect = pygame.Rect(900, 15, 80, 40)
        pygame.draw.rect(self.screen, (100, 100, 100), pause_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, pause_rect, 2, border_radius=5)
        draw_text(self.screen, "Pause", (915, 22), WHITE, FONT_MEDIUM)
        
        restart_rect = pygame.Rect(1000, 15, 100, 40)
        pygame.draw.rect(self.screen, (150, 50, 50), restart_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, restart_rect, 2, border_radius=5)
        draw_text(self.screen, "Restart", (1015, 22), WHITE, FONT_MEDIUM)
    
    def draw_game(self):
        self.screen.fill((135, 206, 235))
        
        self.draw_lawn()
        
        for sun in self.suns:
            sun.draw(self.screen, self.animation_time)
        
        for plant in self.plants:
            plant.draw(self.screen, self.animation_time)
        
        for zombie in self.zombies:
            zombie.draw(self.screen, self.animation_time)
        
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        for effect in self.effects:
            effect.draw(self.screen, self.animation_time)
        
        self.draw_plant_selector()
        self.draw_game_info()
        
        if self.selected_plant:
            mouse_pos = pygame.mouse.get_pos()
            cell = self.get_cell_from_pos(mouse_pos)
            if cell:
                row, col = cell
                x, y = self.get_cell_center(row, col)
                s = pygame.Surface((CELL_WIDTH - 4, CELL_HEIGHT - 4))
                s.set_alpha(128)
                
                if self.selected_plant == 'shovel':
                    if self.grid[row][col] is not None:
                        s.fill(GREEN)
                    else:
                        s.fill(RED)
                else:
                    if self.grid[row][col] is None:
                        s.fill(GREEN)
                    else:
                        s.fill(RED)
                
                self.screen.blit(s, (GRID_OFFSET_X + col * CELL_WIDTH + 2, GRID_OFFSET_Y + row * CELL_HEIGHT + 2))
    
    def draw_menu(self):
        self.screen.fill((135, 206, 235))
        
        title_rect = pygame.Rect(200, 100, 800, 100)
        pygame.draw.rect(self.screen, (80, 50, 20), title_rect, border_radius=10)
        pygame.draw.rect(self.screen, YELLOW, title_rect, 4, border_radius=10)
        
        draw_text(self.screen, "Plants vs. Zombies", (300, 120), YELLOW, FONT_TITLE)
        
        start_rect = pygame.Rect(450, 300, 300, 80)
        pygame.draw.rect(self.screen, GRASS_GREEN, start_rect, border_radius=10)
        pygame.draw.rect(self.screen, DARK_GREEN, start_rect, 4, border_radius=10)
        draw_text(self.screen, "Start Game", (520, 320), WHITE, FONT_LARGE)
        
        instructions = [
            "How to Play:",
            "- Click plants in the top bar to select",
            "- Click on the lawn to place plants",
            "- Collect suns by clicking on them",
            "- Defend your house from zombies!",
            "",
            "Plants:",
            "- Sunflower: Produces suns (50 sun)",
            "- Peashooter: Shoots peas (100 sun)",
            "- Wall-nut: High health (50 sun)",
            "- Cherry Bomb: Area explosion (150 sun)",
            "- Snow Pea: Freezing peas (175 sun)"
        ]
        
        for i, line in enumerate(instructions):
            draw_text(self.screen, line, (200, 420 + i * 25), BLACK, FONT_SMALL)
    
    def draw_paused(self):
        self.draw_game()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_rect = pygame.Rect(400, 250, 400, 200)
        pygame.draw.rect(self.screen, (80, 50, 20), pause_rect, border_radius=10)
        pygame.draw.rect(self.screen, YELLOW, pause_rect, 4, border_radius=10)
        
        draw_text(self.screen, "PAUSED", (510, 290), YELLOW, FONT_LARGE)
        
        resume_rect = pygame.Rect(450, 350, 140, 50)
        pygame.draw.rect(self.screen, GRASS_GREEN, resume_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, resume_rect, 2, border_radius=5)
        draw_text(self.screen, "Resume", (480, 360), WHITE, FONT_MEDIUM)
        
        menu_rect = pygame.Rect(620, 350, 140, 50)
        pygame.draw.rect(self.screen, (150, 50, 50), menu_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, menu_rect, 2, border_radius=5)
        draw_text(self.screen, "Main Menu", (640, 360), WHITE, FONT_MEDIUM)
    
    def draw_victory(self):
        self.screen.fill((135, 206, 235))
        
        victory_rect = pygame.Rect(300, 150, 600, 400)
        pygame.draw.rect(self.screen, (80, 50, 20), victory_rect, border_radius=10)
        pygame.draw.rect(self.screen, YELLOW, victory_rect, 4, border_radius=10)
        
        draw_text(self.screen, "VICTORY!", (480, 200), YELLOW, FONT_TITLE)
        draw_text(self.screen, f"Final Score: {self.score}", (450, 300), WHITE, FONT_LARGE)
        draw_text(self.screen, f"Waves Completed: {TOTAL_WAVES}/{TOTAL_WAVES}", (430, 360), WHITE, FONT_MEDIUM)
        
        play_again_rect = pygame.Rect(400, 450, 180, 60)
        pygame.draw.rect(self.screen, GRASS_GREEN, play_again_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, play_again_rect, 2, border_radius=5)
        draw_text(self.screen, "Play Again", (435, 465), WHITE, FONT_LARGE)
        
        menu_rect = pygame.Rect(620, 450, 180, 60)
        pygame.draw.rect(self.screen, (150, 50, 50), menu_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, menu_rect, 2, border_radius=5)
        draw_text(self.screen, "Main Menu", (655, 465), WHITE, FONT_LARGE)
    
    def draw_defeat(self):
        self.screen.fill((50, 50, 50))
        
        defeat_rect = pygame.Rect(300, 150, 600, 400)
        pygame.draw.rect(self.screen, (80, 20, 20), defeat_rect, border_radius=10)
        pygame.draw.rect(self.screen, RED, defeat_rect, 4, border_radius=10)
        
        draw_text(self.screen, "DEFEAT!", (480, 200), RED, FONT_TITLE)
        draw_text(self.screen, "The zombies got to your house!", (380, 290), WHITE, FONT_MEDIUM)
        draw_text(self.screen, f"Score: {self.score}", (500, 350), YELLOW, FONT_LARGE)
        draw_text(self.screen, f"Wave Reached: {self.current_wave}/{TOTAL_WAVES}", (430, 410), WHITE, FONT_MEDIUM)
        
        retry_rect = pygame.Rect(400, 470, 180, 60)
        pygame.draw.rect(self.screen, GRASS_GREEN, retry_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, retry_rect, 2, border_radius=5)
        draw_text(self.screen, "Try Again", (440, 485), WHITE, FONT_LARGE)
        
        menu_rect = pygame.Rect(620, 470, 180, 60)
        pygame.draw.rect(self.screen, (150, 50, 50), menu_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, menu_rect, 2, border_radius=5)
        draw_text(self.screen, "Main Menu", (655, 485), WHITE, FONT_LARGE)
    
    def handle_menu_click(self, pos):
        x, y = pos
        if 450 <= x <= 750 and 300 <= y <= 380:
            self.reset_game()
            self.state = GameState.PLAYING
    
    def handle_game_click(self, pos):
        x, y = pos
        
        if 900 <= x <= 980 and 15 <= y <= 55:
            self.state = GameState.PAUSED
            return
        
        if 1000 <= x <= 1100 and 15 <= y <= 55:
            self.reset_game()
            return
        
        for sun in self.suns[:]:
            if sun.is_clicked(pos):
                self.sun_count += SUN_VALUE
                self.suns.remove(sun)
                return
        
        if 200 <= x <= 750 and 10 <= y <= 70:
            plant_types = ['sunflower', 'peashooter', 'wallnut', 'cherrybomb', 'snowpea', 'shovel']
            start_x = 200
            spacing = 90
            
            for i, plant_type in enumerate(plant_types):
                px = start_x + i * spacing
                if px <= x <= px + 70:
                    if plant_type == 'shovel':
                        if self.selected_plant == 'shovel':
                            self.selected_plant = None
                        else:
                            self.selected_plant = 'shovel'
                    else:
                        if (self.sun_count >= PLANT_COSTS[plant_type] and 
                            self.plant_cooldowns.get(plant_type, 0) <= 0):
                            if self.selected_plant == plant_type:
                                self.selected_plant = None
                            else:
                                self.selected_plant = plant_type
                    return
        
        if self.selected_plant:
            cell = self.get_cell_from_pos(pos)
            if cell:
                row, col = cell
                
                if self.selected_plant == 'shovel':
                    if self.grid[row][col] is not None:
                        plant = self.grid[row][col]
                        
                        plant_type_name = None
                        if isinstance(plant, Sunflower):
                            plant_type_name = 'sunflower'
                        elif isinstance(plant, Peashooter):
                            plant_type_name = 'peashooter'
                        elif isinstance(plant, Wallnut):
                            plant_type_name = 'wallnut'
                        elif isinstance(plant, CherryBomb):
                            plant_type_name = 'cherrybomb'
                        elif isinstance(plant, SnowPea):
                            plant_type_name = 'snowpea'
                        
                        if plant_type_name:
                            refund = PLANT_COSTS[plant_type_name] // 2
                            self.sun_count += refund
                        
                        self.plants.remove(plant)
                        self.grid[row][col] = None
                else:
                    if self.grid[row][col] is None:
                        cost = PLANT_COSTS[self.selected_plant]
                        if self.sun_count >= cost:
                            x_center, y_center = self.get_cell_center(row, col)
                            
                            if self.selected_plant == 'sunflower':
                                plant = Sunflower(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'peashooter':
                                plant = Peashooter(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'wallnut':
                                plant = Wallnut(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'cherrybomb':
                                plant = CherryBomb(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'snowpea':
                                plant = SnowPea(x_center, y_center, row, col, self.animation_time)
                            
                            self.plants.append(plant)
                            self.grid[row][col] = plant
                            self.sun_count -= cost
                            self.plant_cooldowns[self.selected_plant] = PLANT_COOLDOWNS[self.selected_plant]
    
    def handle_paused_click(self, pos):
        x, y = pos
        
        if 450 <= x <= 590 and 350 <= y <= 400:
            self.state = GameState.PLAYING
        elif 620 <= x <= 760 and 350 <= y <= 400:
            self.reset_game()
            self.state = GameState.MENU
    
    def handle_victory_click(self, pos):
        x, y = pos
        
        if 400 <= x <= 580 and 450 <= y <= 510:
            self.reset_game()
            self.state = GameState.PLAYING
        elif 620 <= x <= 800 and 450 <= y <= 510:
            self.reset_game()
            self.state = GameState.MENU
    
    def handle_defeat_click(self, pos):
        x, y = pos
        
        if 400 <= x <= 580 and 470 <= y <= 530:
            self.reset_game()
            self.state = GameState.PLAYING
        elif 620 <= x <= 800 and 470 <= y <= 530:
            self.reset_game()
            self.state = GameState.MENU
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                
                if self.state == GameState.MENU:
                    self.handle_menu_click(pos)
                elif self.state == GameState.PLAYING:
                    self.handle_game_click(pos)
                elif self.state == GameState.PAUSED:
                    self.handle_paused_click(pos)
                elif self.state == GameState.VICTORY:
                    self.handle_victory_click(pos)
                elif self.state == GameState.DEFEAT:
                    self.handle_defeat_click(pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                
                elif event.key == pygame.K_r:
                    if self.state in [GameState.PLAYING, GameState.PAUSED]:
                        self.reset_game()
                
                elif event.key == pygame.K_m:
                    if self.state in [GameState.PLAYING, GameState.PAUSED]:
                        self.reset_game()
                        self.state = GameState.MENU
    
    def reset_game(self):
        self.plants = []
        self.zombies = []
        self.bullets = []
        self.suns = []
        self.effects = []
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.sun_count = 100
        self.score = 0
        self.current_wave = 1
        self.selected_plant = None
        self.plant_cooldowns = {plant_type: 0 for plant_type in PLANT_COSTS.keys()}
        self.last_sun_spawn = pygame.time.get_ticks()
        self.animation_time = 0
        self.lawn_mowers = [True] * GRID_ROWS
        self._init_wave()
    
    def run(self):
        while self.running:
            self.handle_events()
            
            if self.state == GameState.PLAYING:
                self.update()
            
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.PLAYING:
                self.draw_game()
            elif self.state == GameState.PAUSED:
                self.draw_paused()
            elif self.state == GameState.VICTORY:
                self.draw_victory()
            elif self.state == GameState.DEFEAT:
                self.draw_defeat()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    game = PlantVsZombies()
    game.run()
