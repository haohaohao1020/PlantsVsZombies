import pygame
import sys
import random
import time
import math
from config import *
from entities.plants import (
    Plant, Sunflower, Peashooter, Wallnut, CherryBomb, SnowPea,
    TwinSunflower, Repeater, SplitPea, Threepeater, GatlingPea,
    CabbagePult, KernelPult, MelonPult, WinterMelon,
    TallNut, Pumpkin, Spikeweed, Spikerock, Jalapeno,
    PotatoMine, Chomper, GloomShroom, CoffeeBean, Torchwood,
    Plantern, Blover, LilyPad, TangleKelp, SeaShroom
)
from entities.zombies import (
    Zombie, NormalZombie, ConeZombie, BucketZombie,
    PoleVaulterZombie, FootballZombie, PogoZombie,
    DancingZombie, BackupDancerZombie, BalloonZombie,
    InvisibleZombie, MinerZombie, SnowmanZombie,
    CatapultZombie, Gargantuar, ImpZombie, BungeeZombie,
    IceZombie, FireZombie, DuckyTubeZombie, SnorkelZombie, DolphinRiderZombie
)
from entities.bullets import (
    Bullet, PeaBullet, SnowPeaBullet, FirePeaBullet,
    ProjectileBullet, CabbageBullet, KernelBullet,
    MelonBullet, BasketballBullet, JalapenoFire
)
from entities.suns import Sun
from entities.effects import (
    Effect, ExplosionEffect, DeathEffect, FreezeEffect,
    StunEffect, BurnEffect, SplashEffect, SummonEffect,
    CrushEffect, SpikeDamageEffect, ChompEffect, CoffeeBeanEffect,
    PlanternEffect, BloverEffect, DigEffect, BungeeEffect
)
from ui import draw_text, draw_button

class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    PAUSED = 'paused'
    VICTORY = 'victory'
    DEFEAT = 'defeat'

class GameMode:
    LAWN = 'lawn'
    POOL = 'pool'

class PlantVsZombies:
    def __init__(self):
        pygame.init()
        init_fonts()
        
        global FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_TITLE
        import config
        FONT_SMALL = config.FONT_SMALL
        FONT_MEDIUM = config.FONT_MEDIUM
        FONT_LARGE = config.FONT_LARGE
        FONT_TITLE = config.FONT_TITLE
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Plants vs. Zombies")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GameState.MENU
        self.game_mode = GameMode.LAWN
        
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
    
    def get_current_grid_rows(self):
        if self.game_mode == GameMode.POOL:
            return POOL_GRID_ROWS
        return GRID_ROWS
    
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
        current_rows = self.get_current_grid_rows()
        if 0 <= row < current_rows and 0 <= col < GRID_COLS:
            return (row, col)
        return None
    
    def get_cell_center(self, row, col):
        x = GRID_OFFSET_X + col * CELL_WIDTH + CELL_WIDTH // 2
        y = GRID_OFFSET_Y + row * CELL_HEIGHT + CELL_HEIGHT // 2
        return (x, y)
    
    def spawn_sun(self, x=None, y=None):
        is_pool_mode = self.game_mode == GameMode.POOL
        pool_rows = POOL_ROWS if is_pool_mode else []
        
        if x is None:
            x = random.randint(GRID_OFFSET_X, GRID_OFFSET_X + GRID_COLS * CELL_WIDTH)
            y = -50
            
            if is_pool_mode and pool_rows:
                col = (x - GRID_OFFSET_X) // CELL_WIDTH
                if 0 <= col < GRID_COLS:
                    pass
        else:
            if is_pool_mode and pool_rows:
                row = (y - GRID_OFFSET_Y + 30) // CELL_HEIGHT
                if row in pool_rows:
                    if y < 0:
                        y = GRID_OFFSET_Y + POOL_TOP_GROUND_ROWS[0] * CELL_HEIGHT + CELL_HEIGHT // 2
                        x = random.randint(GRID_OFFSET_X, GRID_OFFSET_X + GRID_COLS * CELL_WIDTH)
        
        sun = Sun(x, y, self.animation_time)
        self.suns.append(sun)
    
    def spawn_zombie(self, zombie_type='normal'):
        is_pool_mode = self.game_mode == GameMode.POOL
        pool_rows = POOL_ROWS if is_pool_mode else []
        current_rows = self.get_current_grid_rows()
        ground_rows = [r for r in range(current_rows) if r not in pool_rows] if is_pool_mode else list(range(current_rows))
        
        is_aquatic_zombie = zombie_type in ['ducky', 'snorkel', 'dolphin']
        
        if is_pool_mode:
            if is_aquatic_zombie:
                row = random.choice(pool_rows) if pool_rows else random.randint(0, current_rows - 1)
            else:
                row = random.choice(ground_rows) if ground_rows else random.randint(0, current_rows - 1)
        else:
            row = random.randint(0, current_rows - 1)
        
        x = SCREEN_WIDTH + 50
        y = GRID_OFFSET_Y + row * CELL_HEIGHT + CELL_HEIGHT // 2
        
        if zombie_type == 'normal':
            zombie = NormalZombie(x, y, row, self.animation_time)
        elif zombie_type == 'cone':
            zombie = ConeZombie(x, y, row, self.animation_time)
        elif zombie_type == 'bucket':
            zombie = BucketZombie(x, y, row, self.animation_time)
        elif zombie_type == 'polevaulter':
            zombie = PoleVaulterZombie(x, y, row, self.animation_time)
        elif zombie_type == 'football':
            zombie = FootballZombie(x, y, row, self.animation_time)
        elif zombie_type == 'pogo':
            zombie = PogoZombie(x, y, row, self.animation_time)
        elif zombie_type == 'dancing':
            zombie = DancingZombie(x, y, row, self.animation_time)
        elif zombie_type == 'backupdancer':
            zombie = BackupDancerZombie(x, y, row, self.animation_time)
        elif zombie_type == 'balloon':
            zombie = BalloonZombie(x, y, row, self.animation_time)
        elif zombie_type == 'invisible':
            zombie = InvisibleZombie(x, y, row, self.animation_time)
        elif zombie_type == 'miner':
            zombie = MinerZombie(x, y, row, self.animation_time)
        elif zombie_type == 'snowman':
            zombie = SnowmanZombie(x, y, row, self.animation_time)
        elif zombie_type == 'catapult':
            zombie = CatapultZombie(x, y, row, self.animation_time)
        elif zombie_type == 'gargantuar':
            zombie = Gargantuar(x, y, row, self.animation_time)
        elif zombie_type == 'imp':
            zombie = ImpZombie(x, y, row, self.animation_time)
        elif zombie_type == 'bungee':
            bungee_x = random.randint(GRID_OFFSET_X + CELL_WIDTH // 2, 
                                      GRID_OFFSET_X + (GRID_COLS - 1) * CELL_WIDTH + CELL_WIDTH // 2)
            zombie = BungeeZombie(bungee_x, 0, row, self.animation_time)
        elif zombie_type == 'ice':
            zombie = IceZombie(x, y, row, self.animation_time)
        elif zombie_type == 'fire':
            zombie = FireZombie(x, y, row, self.animation_time)
        elif zombie_type == 'ducky':
            zombie = DuckyTubeZombie(x, y, row, self.animation_time)
        elif zombie_type == 'snorkel':
            zombie = SnorkelZombie(x, y, row, self.animation_time)
        elif zombie_type == 'dolphin':
            zombie = DolphinRiderZombie(x, y, row, self.animation_time)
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
        is_pool_mode = self.game_mode == GameMode.POOL
        pool_rows = POOL_ROWS if is_pool_mode else []
        
        for bullet in self.bullets[:]:
            for zombie in self.zombies[:]:
                if isinstance(bullet, (CabbageBullet, KernelBullet, MelonBullet)):
                    if bullet.has_landed:
                        continue
                    
                    if zombie.row == bullet.row:
                        if abs(bullet.x - zombie.x) < 50:
                            bullet.has_landed = True
                            zombie.take_damage(bullet.damage)
                            
                            if isinstance(bullet, KernelBullet) and bullet.is_butter:
                                self.effects.append(StunEffect(zombie.x, zombie.y, self.animation_time))
                                if hasattr(zombie, 'stun_timer'):
                                    zombie.stun_timer = BUTTER_STUN_DURATION
                                else:
                                    zombie.stun_timer = BUTTER_STUN_DURATION
                                    zombie.original_speed = zombie.speed
                                    zombie.speed = 0
                            
                            if isinstance(bullet, MelonBullet):
                                self.effects.append(SplashEffect(bullet.x, bullet.y, self.animation_time))
                                for z in self.zombies[:]:
                                    if z != zombie and z.row == zombie.row:
                                        if abs(z.x - bullet.x) < 80:
                                            z.take_damage(bullet.splash_damage)
                                if bullet.is_winter:
                                    for z in self.zombies[:]:
                                        if abs(z.x - bullet.x) < 100:
                                            if not isinstance(z, IceZombie):
                                                z.apply_slow()
                            
                            self.bullets.remove(bullet)
                            break
                elif isinstance(bullet, (PeaBullet, SnowPeaBullet, FirePeaBullet)):
                    if zombie.row == bullet.row:
                        if isinstance(zombie, BalloonZombie) and zombie.has_balloon:
                            pass
                        elif isinstance(zombie, InvisibleZombie) and not zombie.is_revealed:
                            pass
                        elif is_pool_mode and zombie.row in pool_rows:
                            if hasattr(zombie, 'is_aquatic') and zombie.is_aquatic:
                                pass
                            elif abs(bullet.x - zombie.x) < 40:
                                for torchwood in [p for p in self.plants if isinstance(p, Torchwood)]:
                                    if (abs(bullet.x - torchwood.x) < 40 and 
                                        abs(bullet.y - torchwood.y) < 40):
                                        if not isinstance(bullet, FirePeaBullet) and isinstance(bullet, PeaBullet):
                                            bullet = FirePeaBullet(bullet.x, bullet.y, bullet.row)
                                            break
                                
                                damage = bullet.damage
                                if isinstance(zombie, FireZombie) and isinstance(bullet, (FirePeaBullet)):
                                    damage = damage // 2
                                
                                zombie.take_damage(damage)
                                
                                if isinstance(bullet, SnowPeaBullet):
                                    if not isinstance(zombie, IceZombie):
                                        zombie.apply_slow()
                                
                                self.bullets.remove(bullet)
                                break
                        elif abs(bullet.x - zombie.x) < 40:
                            for torchwood in [p for p in self.plants if isinstance(p, Torchwood)]:
                                if (abs(bullet.x - torchwood.x) < 40 and 
                                    abs(bullet.y - torchwood.y) < 40):
                                    if not isinstance(bullet, FirePeaBullet) and isinstance(bullet, PeaBullet):
                                        bullet = FirePeaBullet(bullet.x, bullet.y, bullet.row)
                                        break
                            
                            damage = bullet.damage
                            if isinstance(zombie, FireZombie) and isinstance(bullet, (FirePeaBullet)):
                                damage = damage // 2
                            
                            zombie.take_damage(damage)
                            
                            if isinstance(bullet, SnowPeaBullet):
                                if not isinstance(zombie, IceZombie):
                                    zombie.apply_slow()
                            
                            self.bullets.remove(bullet)
                            break
        
        for zombie in self.zombies[:]:
            if isinstance(zombie, (PoleVaulterZombie, PogoZombie)):
                for plant in self.plants[:]:
                    if zombie.row == plant.row:
                        if 0 < zombie.x - plant.x < 80:
                            if isinstance(plant, TallNut):
                                if isinstance(zombie, PoleVaulterZombie):
                                    zombie.has_pole = False
                                    zombie.speed = 0.3
                            else:
                                if isinstance(zombie, PoleVaulterZombie) and zombie.has_pole:
                                    zombie.start_jump()
                                    zombie.x -= 60
                                elif isinstance(zombie, PogoZombie) and zombie.has_pogo:
                                    zombie.x -= 40
                            break
            
            if isinstance(zombie, DancingZombie) and zombie.has_summoned:
                pass
            
            if isinstance(zombie, DancingZombie) and zombie.has_summoned is False:
                if zombie.summon_timer >= 2000:
                    zombie.has_summoned = True
                    self.effects.append(SummonEffect(zombie.x, zombie.y, self.animation_time))
                    for offset in [-1, 1]:
                        backup_row = zombie.row + offset
                        current_rows = self.get_current_grid_rows()
                        if 0 <= backup_row < current_rows:
                            backup = BackupDancerZombie(
                                zombie.x + offset * 60,
                                GRID_OFFSET_Y + backup_row * CELL_HEIGHT + CELL_HEIGHT // 2,
                                backup_row,
                                self.animation_time
                            )
                            self.zombies.append(backup)
            
            if isinstance(zombie, Gargantuar):
                if zombie.health < zombie.max_health * 0.5 and zombie.has_imp:
                    if zombie.throw_imp():
                        imp = ImpZombie(
                            zombie.x - 100,
                            GRID_OFFSET_Y + zombie.row * CELL_HEIGHT + CELL_HEIGHT // 2,
                            zombie.row,
                            self.animation_time
                        )
                        imp.start_thrown(100)
                        self.zombies.append(imp)
            
            if isinstance(zombie, MinerZombie) and not zombie.is_underground and not zombie.has_emerged:
                if zombie.x < SCREEN_WIDTH * 0.7:
                    target_x = GRID_OFFSET_X + GRID_COLS * CELL_WIDTH - 100
                    zombie.start_digging(target_x)
                    self.effects.append(DigEffect(zombie.x, zombie.y, self.animation_time))
            
            if isinstance(zombie, BungeeZombie) and not zombie.is_descending and not zombie.is_ascending:
                if zombie.current_depth >= zombie.target_depth:
                    col = (int(zombie.x) - GRID_OFFSET_X) // CELL_WIDTH
                    if 0 <= col < GRID_COLS:
                        for plant in self.plants[:]:
                            if plant.col == col:
                                self.effects.append(BungeeEffect(zombie.x, zombie.y, self.animation_time))
                                zombie.grab_plant(plant)
                                row, col = plant.row, plant.col
                                self.grid[row][col] = None
                                if plant in self.plants:
                                    self.plants.remove(plant)
                                break
            
            if isinstance(zombie, CatapultZombie) and zombie.can_attack():
                for plant in self.plants[:]:
                    if plant.row == zombie.row and plant.x < zombie.x:
                        zombie.reset_attack()
                        basketball = BasketballBullet(
                            zombie.x - 50,
                            zombie.y - 20,
                            zombie.row
                        )
                        self.bullets.append(basketball)
                        break
            
            if isinstance(zombie, Gargantuar):
                for plant in self.plants[:]:
                    if zombie.row == plant.row:
                        if abs(zombie.x - plant.x) < 60:
                            zombie.is_attacking = True
                            zombie.start_swing()
                            self.effects.append(CrushEffect(plant.x, plant.y, self.animation_time))
                            plant.health -= 300
                            break
            else:
                for plant in self.plants[:]:
                    if zombie.row == plant.row:
                        if isinstance(zombie, InvisibleZombie) and not zombie.is_revealed:
                            if abs(zombie.x - plant.x) < 50:
                                zombie.is_attacking = True
                                zombie.attacking_plant = plant
                                if zombie.attack_cooldown <= 0:
                                    plant.take_damage(zombie.damage)
                                    zombie.attack_cooldown = 60
                                break
                        elif isinstance(zombie, BalloonZombie) and zombie.has_balloon:
                            pass
                        elif abs(zombie.x - plant.x) < 50:
                            zombie.is_attacking = True
                            zombie.attacking_plant = plant
                            if zombie.attack_cooldown <= 0:
                                plant.take_damage(zombie.damage)
                                zombie.attack_cooldown = 60
                            break
                else:
                    zombie.is_attacking = False
                    zombie.attacking_plant = None
            
            if isinstance(zombie, FireZombie):
                for plant in self.plants[:]:
                    if zombie.row == plant.row:
                        if abs(zombie.x - plant.x) < 80:
                            if not isinstance(plant, (Wallnut, TallNut, Spikeweed, Spikerock)):
                                if random.random() < 0.01:
                                    plant.take_damage(5)
                                    self.effects.append(BurnEffect(plant.x, plant.y, self.animation_time))
        
        for plant in self.plants[:]:
            if plant.health <= 0:
                row, col = plant.row, plant.col
                
                if isinstance(plant, LilyPad):
                    if plant.top_plant:
                        if plant.top_plant in self.plants:
                            self.plants.remove(plant.top_plant)
                        self.effects.append(DeathEffect(plant.top_plant.x, plant.top_plant.y, self.animation_time))
                    if self.grid[row][col] is plant:
                        self.grid[row][col] = None
                    if plant in self.plants:
                        self.plants.remove(plant)
                elif hasattr(plant, 'on_lily_pad') and plant.on_lily_pad:
                    if plant in self.plants:
                        self.plants.remove(plant)
                else:
                    if self.grid[row][col] is plant:
                        self.grid[row][col] = None
                    if plant in self.plants:
                        self.plants.remove(plant)
        
        for zombie in self.zombies[:]:
            if zombie.health <= 0:
                self.effects.append(DeathEffect(zombie.x, zombie.y, self.animation_time))
                if zombie in self.zombies:
                    self.zombies.remove(zombie)
                self.score += 100
                
                if isinstance(zombie, SnowmanZombie):
                    self.sun_count += 500
        
        for zombie in self.zombies[:]:
            if isinstance(zombie, BungeeZombie):
                continue
            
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
            elif isinstance(plant, TwinSunflower):
                if plant.can_produce_sun():
                    for _ in range(2):
                        x, y = plant.x + random.randint(-20, 20), plant.y - 30
                        self.spawn_sun(x, y)
                    plant.reset_sun_timer()
            elif isinstance(plant, (Peashooter, SnowPea, Repeater, Threepeater, GatlingPea)):
                has_zombie_in_row = any(z.row == plant.row and z.x > plant.x for z in self.zombies)
                if isinstance(plant, Threepeater):
                    has_zombie_adjacent = any(
                        (abs(z.row - plant.row) <= 1) and z.x > plant.x 
                        for z in self.zombies
                    )
                    has_zombie_in_row = has_zombie_in_row or has_zombie_adjacent
                
                if has_zombie_in_row and plant.can_shoot():
                    if isinstance(plant, Peashooter):
                        bullet = PeaBullet(plant.x + 30, plant.y, plant.row)
                        self.bullets.append(bullet)
                    elif isinstance(plant, SnowPea):
                        bullet = SnowPeaBullet(plant.x + 30, plant.y, plant.row)
                        self.bullets.append(bullet)
                    elif isinstance(plant, Repeater):
                        bullet1 = PeaBullet(plant.x + 30, plant.y, plant.row)
                        bullet2 = PeaBullet(plant.x + 30 + 15, plant.y, plant.row)
                        self.bullets.append(bullet1)
                        self.bullets.append(bullet2)
                    elif isinstance(plant, Threepeater):
                        current_rows = self.get_current_grid_rows()
                        for row_offset in [-1, 0, 1]:
                            target_row = plant.row + row_offset
                            if 0 <= target_row < current_rows:
                                bullet = PeaBullet(plant.x + 30, plant.y + row_offset * 40, target_row)
                                self.bullets.append(bullet)
                    elif isinstance(plant, GatlingPea):
                        for i in range(4):
                            bullet = PeaBullet(plant.x + 30 + i * 10, plant.y, plant.row)
                            self.bullets.append(bullet)
                    plant.reset_shoot_timer()
            elif isinstance(plant, (CabbagePult, KernelPult, MelonPult, WinterMelon)):
                has_zombie_in_row = any(z.row == plant.row and z.x > plant.x for z in self.zombies)
                if has_zombie_in_row and plant.can_shoot():
                    if isinstance(plant, CabbagePult):
                        bullet = CabbageBullet(plant.x, plant.y - 20, plant.row)
                        self.bullets.append(bullet)
                    elif isinstance(plant, KernelPult):
                        is_butter = random.random() < BUTTER_CHANCE
                        bullet = KernelBullet(plant.x, plant.y - 20, plant.row, is_butter)
                        self.bullets.append(bullet)
                    elif isinstance(plant, MelonPult):
                        bullet = MelonBullet(plant.x, plant.y - 20, plant.row, is_winter=False)
                        self.bullets.append(bullet)
                    elif isinstance(plant, WinterMelon):
                        bullet = MelonBullet(plant.x, plant.y - 20, plant.row, is_winter=True)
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
            elif isinstance(plant, Jalapeno):
                if plant.should_explode():
                    self.effects.append(ExplosionEffect(plant.x, plant.y, self.animation_time))
                    for zombie in self.zombies[:]:
                        if zombie.row == plant.row:
                            zombie.take_damage(1800)
                            if hasattr(zombie, 'start_melting'):
                                zombie.start_melting()
                    row, col = plant.row, plant.col
                    self.grid[row][col] = None
                    self.plants.remove(plant)
            elif isinstance(plant, PotatoMine):
                if plant.is_armed:
                    for zombie in self.zombies[:]:
                        if zombie.row == plant.row:
                            if abs(zombie.x - plant.x) < 60:
                                self.effects.append(ExplosionEffect(plant.x, plant.y, self.animation_time))
                                for z in self.zombies[:]:
                                    if z.row == plant.row:
                                        if abs(z.x - plant.x) < 80:
                                            z.take_damage(1800)
                                row, col = plant.row, plant.col
                                self.grid[row][col] = None
                                if plant in self.plants:
                                    self.plants.remove(plant)
                                break
            elif isinstance(plant, Chomper):
                if plant.can_bite():
                    for zombie in self.zombies[:]:
                        if zombie.row == plant.row:
                            if 0 < zombie.x - plant.x < 70:
                                if zombie.health <= 300:
                                    self.effects.append(ChompEffect(plant.x, plant.y, self.animation_time))
                                    zombie.take_damage(10000)
                                    plant.start_digesting()
                                break
            elif isinstance(plant, GloomShroom):
                if plant.can_attack():
                    plant.reset_attack_timer()
                    for zombie in self.zombies[:]:
                        if abs(zombie.row - plant.row) <= 1:
                            if abs(zombie.x - plant.x) < 120:
                                zombie.take_damage(plant.damage)
            elif isinstance(plant, (Spikeweed, Spikerock)):
                for zombie in self.zombies[:]:
                    if zombie.row == plant.row:
                        if abs(zombie.x - plant.x) < 40:
                            if hasattr(zombie, 'is_crusher') or isinstance(zombie, (Gargantuar, CatapultZombie)):
                                extra_damage = plant.damage * 3
                                zombie.take_damage(extra_damage)
                                self.effects.append(SpikeDamageEffect(plant.x, plant.y, self.animation_time))
                                if isinstance(plant, Spikeweed):
                                    plant.health -= 50
                            else:
                                zombie.take_damage(plant.damage)
            elif isinstance(plant, Plantern):
                for zombie in self.zombies[:]:
                    if isinstance(zombie, InvisibleZombie) and not zombie.is_revealed:
                        distance = math.sqrt((zombie.x - plant.x) ** 2 + 
                                           (zombie.row - plant.row) ** 2 * CELL_HEIGHT ** 2)
                        if distance < plant.light_radius:
                            zombie.reveal()
                            self.effects.append(PlanternEffect(plant.x, plant.y, self.animation_time))
            elif isinstance(plant, Blover):
                for zombie in self.zombies[:]:
                    if isinstance(zombie, BalloonZombie) and zombie.has_balloon:
                        zombie.pop_balloon()
                        plant.start_blowing()
                        self.effects.append(BloverEffect(plant.x, plant.y, self.animation_time))
                        for z in self.zombies[:]:
                            z.speed *= 0.7
            elif isinstance(plant, Torchwood):
                pass
            elif isinstance(plant, CoffeeBean):
                pass
        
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
        is_pool_mode = self.game_mode == GameMode.POOL
        pool_rows = POOL_ROWS if is_pool_mode else []
        current_rows = self.get_current_grid_rows()
        
        for row in range(current_rows):
            for col in range(GRID_COLS):
                x = GRID_OFFSET_X + col * CELL_WIDTH
                y = GRID_OFFSET_Y + row * CELL_HEIGHT
                
                if is_pool_mode and row in pool_rows:
                    if (row + col) % 2 == 0:
                        color = WATER_BLUE
                    else:
                        color = WATER_DARK_BLUE
                    
                    pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                    pygame.draw.rect(self.screen, WATER_DARK_BLUE, (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
                    
                    wave_offset = (self.animation_time * 0.01 + col * 0.2) % 6.28
                    wave_y = y + CELL_HEIGHT // 2 + math.sin(wave_offset) * 3
                    pygame.draw.circle(self.screen, WATER_LIGHT_BLUE, (x + CELL_WIDTH // 2, int(wave_y)), 4, 1)
                else:
                    if (row + col) % 2 == 0:
                        color = GRASS_GREEN
                    else:
                        color = GRASS_DARK
                    
                    pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                    pygame.draw.rect(self.screen, DARK_GREEN, (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
        
        house_rect = pygame.Rect(20, GRID_OFFSET_Y, HOUSE_WIDTH, current_rows * CELL_HEIGHT)
        pygame.draw.rect(self.screen, (210, 180, 140), house_rect)
        pygame.draw.rect(self.screen, BROWN, house_rect, 3)
        
        door_x = 50
        door_y = GRID_OFFSET_Y + current_rows * CELL_HEIGHT // 2 - 40
        pygame.draw.rect(self.screen, BROWN, (door_x, door_y, 40, 80))
        pygame.draw.circle(self.screen, YELLOW, (door_x + 35, door_y + 40), 4)
        
        for i in range(3):
            window_x = 30 + i * 25
            window_y = GRID_OFFSET_Y + 30
            pygame.draw.rect(self.screen, (135, 206, 235), (window_x, window_y, 20, 25))
            pygame.draw.rect(self.screen, BROWN, (window_x, window_y, 20, 25), 2)
        
        for row in range(len(self.lawn_mowers)):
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
        selector_y = SCREEN_HEIGHT - 130
        selector_height = 120
        
        start_x = 180
        spacing = 55
        
        pygame.draw.rect(self.screen, (80, 50, 20), (160, selector_y, 1020, selector_height), border_radius=5)
        pygame.draw.rect(self.screen, (120, 80, 30), (162, selector_y + 2, 1016, selector_height - 4), border_radius=3)
        
        sun_panel = pygame.Rect(20, selector_y, 130, selector_height)
        pygame.draw.rect(self.screen, (80, 50, 20), sun_panel, border_radius=5)
        pygame.draw.rect(self.screen, (255, 215, 0), sun_panel, 2, border_radius=5)
        
        pygame.draw.circle(self.screen, SUN_YELLOW, (50, selector_y + 40), 18)
        pygame.draw.circle(self.screen, SUN_ORANGE, (50, selector_y + 40), 15)
        draw_text(self.screen, str(self.sun_count), (80, selector_y + 28), WHITE, FONT_MEDIUM)
        draw_text(self.screen, "Suns", (65, selector_y + 55), YELLOW, FONT_SMALL)
        
        plant_types = [
            'sunflower', 'peashooter', 'wallnut', 'cherrybomb', 'snowpea',
            'twinsunflower', 'repeater', 'threepeater', 'gatlingpea',
            'cabbagepult', 'kernelpult', 'melonpult', 'wintermelon',
            'tallnut', 'spikeweed', 'spikerock', 'jalapeno',
            'potatomine', 'chomper', 'gloomshroom', 'coffeebean',
            'torchwood', 'plantern', 'blover', 'pumpkin',
            'lilypad', 'tanglekelp', 'sea-shroom'
        ]
        
        plants_per_row = 14
        for i, plant_type in enumerate(plant_types):
            if plant_type not in PLANT_COSTS:
                continue
            
            row = i // plants_per_row
            col = i % plants_per_row
            x = start_x + col * spacing
            y = selector_y + 5 + row * 55
            
            rect = pygame.Rect(x, y, 50, 50)
            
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
            
            preview_x = x + 25
            preview_y = y + 22
            
            method_name = f'draw_{plant_type.replace("-", "_")}_preview'
            preview_method = getattr(self, method_name, None)
            if preview_method:
                preview_method(preview_x, preview_y)
            
            cost_color = RED if not can_afford else WHITE
            draw_text(self.screen, str(PLANT_COSTS[plant_type]), (x + 12, y + 42), cost_color, FONT_SMALL)
            
            if on_cooldown:
                cooldown_ratio = cooldown / PLANT_COOLDOWNS[plant_type]
                cooldown_height = int(50 * cooldown_ratio)
                s = pygame.Surface((50, cooldown_height))
                s.set_alpha(128)
                s.fill(BLACK)
                self.screen.blit(s, (x, y + 50 - cooldown_height))
        
        shovel_row = len(plant_types) // plants_per_row
        shovel_col = len(plant_types) % plants_per_row
        if shovel_col == 0:
            shovel_row -= 1
            shovel_col = plants_per_row - 1
        else:
            shovel_col = min(shovel_col, plants_per_row - 1)
        
        shovel_x = start_x + shovel_col * spacing
        shovel_y = selector_y + 5 + shovel_row * 55
        
        if shovel_x + 50 > 1150:
            shovel_row = 1 if len(plant_types) <= plants_per_row else 2
            shovel_x = start_x + 13 * spacing
            shovel_y = selector_y + 5 + (shovel_row - 1) * 55
        
        shovel_rect = pygame.Rect(shovel_x, shovel_y, 50, 50)
        
        is_shovel_selected = self.selected_plant == 'shovel'
        
        if is_shovel_selected:
            pygame.draw.rect(self.screen, YELLOW, shovel_rect, border_radius=3)
        else:
            pygame.draw.rect(self.screen, (200, 200, 200), shovel_rect, border_radius=3)
        
        shovel_preview_x = shovel_x + 25
        shovel_preview_y = shovel_y + 22
        self.draw_shovel_preview(shovel_preview_x, shovel_preview_y)
        
        draw_text(self.screen, "Shovel", (shovel_x + 8, shovel_y + 42), WHITE, FONT_SMALL)
    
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
    
    def draw_twinsunflower_preview(self, x, y):
        import math
        for offset_x, offset_y in [(-10, -3), (10, -3)]:
            px = x + offset_x
            py = y + offset_y
            for angle in range(0, 360, 60):
                rad = math.radians(angle)
                petal_x = px + math.cos(rad) * 7
                petal_y = py + math.sin(rad) * 7
                pygame.draw.ellipse(self.screen, YELLOW, (petal_x - 3, petal_y - 3, 6, 6))
            pygame.draw.circle(self.screen, ORANGE, (px, py), 4)
        pygame.draw.rect(self.screen, GREEN, (x - 2, y + 5, 4, 8))
    
    def draw_repeater_preview(self, x, y):
        pygame.draw.circle(self.screen, GREEN, (x, y - 5), 12)
        pygame.draw.ellipse(self.screen, DARK_GREEN, (x + 3, y - 10, 22, 12))
        pygame.draw.circle(self.screen, BLACK, (x + 20, y - 7), 3)
        pygame.draw.circle(self.screen, BLACK, (x + 20, y - 1), 3)
        pygame.draw.rect(self.screen, GREEN, (x - 3, y + 5, 6, 10))
    
    def draw_threepeater_preview(self, x, y):
        for offset_y in [-8, 0, 8]:
            pygame.draw.circle(self.screen, GREEN, (x, y - 5 + offset_y), 8)
            pygame.draw.ellipse(self.screen, DARK_GREEN, (x + 3, y - 10 + offset_y, 14, 10))
            pygame.draw.circle(self.screen, BLACK, (x + 14, y - 6 + offset_y), 3)
        pygame.draw.rect(self.screen, GREEN, (x - 3, y + 10, 6, 8))
    
    def draw_gatlingpea_preview(self, x, y):
        pygame.draw.circle(self.screen, DARK_GREEN, (x, y - 5), 13)
        pygame.draw.ellipse(self.screen, GREEN, (x + 2, y - 12, 28, 16))
        for i in range(4):
            pygame.draw.circle(self.screen, BLACK, (x + 24, y - 12 + i * 5), 2)
        pygame.draw.rect(self.screen, DARK_GREEN, (x - 3, y + 5, 6, 10))
    
    def draw_cabbagepult_preview(self, x, y):
        pygame.draw.rect(self.screen, GREEN, (x - 4, y + 2, 8, 12))
        pygame.draw.ellipse(self.screen, (100, 200, 100), (x - 10, y - 12, 20, 18))
        pygame.draw.ellipse(self.screen, DARK_GREEN, (x - 8, y - 10, 16, 14), 1)
        pygame.draw.ellipse(self.screen, LIGHT_GREEN, (x - 5, y - 20, 10, 12))
    
    def draw_kernelpult_preview(self, x, y):
        pygame.draw.rect(self.screen, GREEN, (x - 4, y + 2, 8, 12))
        pygame.draw.ellipse(self.screen, (100, 200, 100), (x - 10, y - 12, 20, 18))
        pygame.draw.ellipse(self.screen, YELLOW, (x - 5, y - 20, 8, 10))
        pygame.draw.ellipse(self.screen, ORANGE, (x - 3, y - 18, 4, 6))
    
    def draw_melonpult_preview(self, x, y):
        pygame.draw.rect(self.screen, GREEN, (x - 5, y + 5, 10, 10))
        pygame.draw.ellipse(self.screen, (100, 200, 100), (x - 12, y - 10, 24, 20))
        pygame.draw.ellipse(self.screen, (50, 150, 50), (x - 14, y - 8, 28, 18), 2)
        pygame.draw.ellipse(self.screen, (80, 150, 80), (x - 8, y - 18, 16, 12))
    
    def draw_wintermelon_preview(self, x, y):
        pygame.draw.rect(self.screen, CYAN, (x - 5, y + 5, 10, 10))
        pygame.draw.ellipse(self.screen, (100, 180, 200), (x - 12, y - 10, 24, 20))
        pygame.draw.ellipse(self.screen, (50, 120, 180), (x - 14, y - 8, 28, 18), 2)
        pygame.draw.ellipse(self.screen, BLUE, (x - 8, y - 18, 16, 12))
        pygame.draw.circle(self.screen, WHITE, (x - 5, y - 5), 2)
        pygame.draw.circle(self.screen, WHITE, (x + 3, y - 2), 2)
    
    def draw_tallnut_preview(self, x, y):
        pygame.draw.ellipse(self.screen, BROWN, (x - 12, y - 18, 24, 35))
        pygame.draw.rect(self.screen, (80, 60, 40), (x - 10, y - 15, 20, 4))
        pygame.draw.rect(self.screen, (80, 60, 40), (x - 10, y + 5, 20, 4))
        pygame.draw.arc(self.screen, DARK_BROWN, (x - 8, y - 10, 16, 12), 0, 3.14, 2)
    
    def draw_spikeweed_preview(self, x, y):
        for i in range(4):
            spike_x = x - 8 + i * 5
            pygame.draw.polygon(self.screen, (80, 80, 80), [
                (spike_x, y + 8),
                (spike_x - 2, y + 2),
                (spike_x + 2, y + 2)
            ])
        pygame.draw.rect(self.screen, (60, 60, 60), (x - 10, y + 5, 20, 5))
    
    def draw_spikerock_preview(self, x, y):
        for i in range(4):
            spike_x = x - 8 + i * 5
            pygame.draw.polygon(self.screen, (120, 120, 120), [
                (spike_x, y + 8),
                (spike_x - 2, y - 2),
                (spike_x + 2, y - 2)
            ])
        pygame.draw.rect(self.screen, (80, 80, 80), (x - 12, y + 5, 24, 6))
        pygame.draw.rect(self.screen, (100, 100, 100), (x - 10, y + 3, 20, 3))
    
    def draw_jalapeno_preview(self, x, y):
        pygame.draw.ellipse(self.screen, (50, 150, 50), (x - 4, y - 10, 8, 22))
        pygame.draw.ellipse(self.screen, DARK_GREEN, (x - 5, y - 12, 10, 26), 1)
        pygame.draw.ellipse(self.screen, GREEN, (x - 5, y - 18, 10, 8))
        pygame.draw.ellipse(self.screen, (255, 100, 0), (x - 8, y - 22, 16, 8))
        pygame.draw.ellipse(self.screen, YELLOW, (x - 5, y - 24, 10, 5))
    
    def draw_potatomine_preview(self, x, y):
        pygame.draw.ellipse(self.screen, (100, 70, 50), (x - 10, y - 5, 20, 18))
        pygame.draw.ellipse(self.screen, (80, 50, 30), (x - 8, y - 3, 16, 14), 1)
        pygame.draw.circle(self.screen, WHITE, (x - 3, y - 5), 3)
        pygame.draw.circle(self.screen, WHITE, (x + 4, y - 5), 3)
        pygame.draw.circle(self.screen, BLACK, (x - 2, y - 5), 1)
        pygame.draw.circle(self.screen, BLACK, (x + 5, y - 5), 1)
    
    def draw_chomper_preview(self, x, y):
        pygame.draw.circle(self.screen, GREEN, (x, y - 3), 12)
        pygame.draw.ellipse(self.screen, DARK_GREEN, (x, y - 3, 15, 12))
        pygame.draw.ellipse(self.screen, (200, 50, 50), (x + 5, y - 8, 12, 10))
        pygame.draw.circle(self.screen, WHITE, (x - 5, y - 6), 3)
        pygame.draw.circle(self.screen, WHITE, (x + 6, y - 6), 3)
        pygame.draw.rect(self.screen, GREEN, (x - 3, y + 6, 6, 8))
    
    def draw_gloomshroom_preview(self, x, y):
        pygame.draw.ellipse(self.screen, DARK_PURPLE, (x - 10, y - 8, 20, 16))
        pygame.draw.ellipse(self.screen, PURPLE, (x - 12, y - 15, 24, 12))
        pygame.draw.circle(self.screen, (40, 20, 70), (x - 4, y - 12), 2)
        pygame.draw.circle(self.screen, (40, 20, 70), (x + 4, y - 10), 2)
        pygame.draw.circle(self.screen, RED, (x - 4, y - 3), 2)
        pygame.draw.circle(self.screen, RED, (x + 4, y - 3), 2)
        pygame.draw.rect(self.screen, (80, 50, 120), (x - 3, y + 5, 6, 8))
    
    def draw_coffeebean_preview(self, x, y):
        pygame.draw.ellipse(self.screen, (120, 80, 40), (x - 8, y - 10, 16, 22))
        pygame.draw.ellipse(self.screen, (80, 50, 25), (x - 8, y - 10, 16, 22), 1)
        pygame.draw.ellipse(self.screen, (150, 100, 60), (x - 5, y - 8, 10, 16))
        pygame.draw.line(self.screen, (60, 40, 20), (x - 4, y - 6), (x - 4, y + 4), 1)
        pygame.draw.line(self.screen, (60, 40, 20), (x + 4, y - 6), (x + 4, y + 4), 1)
    
    def draw_torchwood_preview(self, x, y):
        pygame.draw.rect(self.screen, (150, 80, 40), (x - 6, y - 5, 12, 25))
        pygame.draw.rect(self.screen, (120, 60, 30), (x - 6, y - 5, 12, 25), 1)
        pygame.draw.ellipse(self.screen, BROWN, (x - 8, y - 18, 16, 15))
        pygame.draw.polygon(self.screen, ORANGE, [
            (x, y - 30),
            (x - 6, y - 18),
            (x + 6, y - 18)
        ])
        pygame.draw.polygon(self.screen, YELLOW, [
            (x, y - 26),
            (x - 3, y - 18),
            (x + 3, y - 18)
        ])
    
    def draw_plantern_preview(self, x, y):
        pygame.draw.rect(self.screen, (100, 70, 40), (x - 2, y + 2, 4, 12))
        pygame.draw.ellipse(self.screen, (200, 150, 50), (x - 10, y - 12, 20, 18))
        pygame.draw.ellipse(self.screen, (220, 180, 100), (x - 8, y - 10, 16, 14))
        pygame.draw.ellipse(self.screen, GOLD, (x - 5, y - 18, 10, 8))
        pygame.draw.line(self.screen, (80, 50, 20), (x - 7, y - 4), (x + 7, y - 4), 1)
    
    def draw_blover_preview(self, x, y):
        import math
        pygame.draw.rect(self.screen, (60, 120, 60), (x - 2, y + 2, 4, 12))
        for angle in range(0, 360, 90):
            rad = math.radians(angle)
            leaf_x = x + math.cos(rad) * 6
            leaf_y = y - 3 + math.sin(rad) * 6
            pygame.draw.ellipse(self.screen, LIGHT_GREEN, (leaf_x - 5, leaf_y - 8, 10, 16))
        pygame.draw.circle(self.screen, (80, 150, 80), (x, y - 3), 8)
    
    def draw_pumpkin_preview(self, x, y):
        pygame.draw.ellipse(self.screen, ORANGE, (x - 10, y - 12, 20, 25))
        pygame.draw.ellipse(self.screen, (200, 100, 0), (x - 10, y - 12, 20, 25), 2)
        pygame.draw.polygon(self.screen, GREEN, [
            (x, y - 18),
            (x - 3, y - 12),
            (x + 3, y - 12)
        ])
        pygame.draw.rect(self.screen, BLACK, (x - 6, y - 6, 4, 5))
        pygame.draw.rect(self.screen, BLACK, (x + 2, y - 6, 4, 5))
        pygame.draw.rect(self.screen, BLACK, (x - 5, y + 2, 10, 4))
    
    def draw_lilypad_preview(self, x, y):
        pygame.draw.ellipse(self.screen, (50, 180, 50), (x - 12, y - 8, 24, 18))
        pygame.draw.ellipse(self.screen, (30, 150, 30), (x - 12, y - 8, 24, 18), 2)
        pygame.draw.arc(self.screen, (20, 120, 20), (x - 8, y - 5, 16, 12), 0.2, 2.9, 1)
        pygame.draw.ellipse(self.screen, WATER_LIGHT_BLUE, (x - 8, y - 5, 16, 12), 1)
    
    def draw_tanglekelp_preview(self, x, y):
        pygame.draw.ellipse(self.screen, (20, 80, 20), (x - 8, y - 5, 16, 20))
        pygame.draw.ellipse(self.screen, (30, 120, 30), (x - 6, y - 8, 12, 8))
        pygame.draw.ellipse(self.screen, (30, 120, 30), (x - 8, y - 3, 8, 6))
        pygame.draw.ellipse(self.screen, (30, 120, 30), (x - 2, y - 3, 8, 6))
        pygame.draw.rect(self.screen, (15, 60, 15), (x - 2, y + 8, 4, 8))
    
    def draw_sea_shroom_preview(self, x, y):
        pygame.draw.rect(self.screen, (60, 140, 180), (x - 3, y + 2, 6, 12))
        pygame.draw.ellipse(self.screen, (80, 160, 200), (x - 10, y - 10, 20, 15))
        pygame.draw.ellipse(self.screen, (100, 180, 220), (x - 8, y - 8, 16, 12))
        pygame.draw.circle(self.screen, (0, 0, 139), (x - 4, y - 6), 2)
        pygame.draw.circle(self.screen, (0, 0, 139), (x + 3, y - 5), 2)
        pygame.draw.circle(self.screen, (0, 0, 139), (x - 1, y - 3), 1)
    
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
        
        title_rect = pygame.Rect(200, 80, 800, 100)
        pygame.draw.rect(self.screen, (80, 50, 20), title_rect, border_radius=10)
        pygame.draw.rect(self.screen, YELLOW, title_rect, 4, border_radius=10)
        
        draw_text(self.screen, "Plants vs. Zombies", (300, 100), YELLOW, FONT_TITLE)
        
        lawn_rect = pygame.Rect(350, 250, 200, 80)
        pygame.draw.rect(self.screen, GRASS_GREEN, lawn_rect, border_radius=10)
        pygame.draw.rect(self.screen, DARK_GREEN, lawn_rect, 4, border_radius=10)
        draw_text(self.screen, "Lawn", (420, 270), WHITE, FONT_LARGE)
        draw_text(self.screen, "Classic", (400, 310), WHITE, FONT_SMALL)
        
        pool_rect = pygame.Rect(650, 250, 200, 80)
        pygame.draw.rect(self.screen, WATER_BLUE, pool_rect, border_radius=10)
        pygame.draw.rect(self.screen, WATER_DARK_BLUE, pool_rect, 4, border_radius=10)
        draw_text(self.screen, "Pool", (720, 270), WHITE, FONT_LARGE)
        draw_text(self.screen, "With Water", (690, 310), WHITE, FONT_SMALL)
        
        instructions = [
            "How to Play:",
            "- Click plants in the top bar to select",
            "- Click on the lawn to place plants",
            "- Collect suns by clicking on them",
            "- Defend your house from zombies!",
            "",
            "Pool Mode Special Rules:",
            "- Water rows (rows 2-4) need Lily Pads first",
            "- Aquatic zombies only move in water",
            "- Straight shooters can't hit aquatic zombies",
            "- Use lobbers (Cabbage-pult, etc.) or aquatic plants",
            "- No natural suns over water - rely on Sunflowers"
        ]
        
        for i, line in enumerate(instructions):
            draw_text(self.screen, line, (200, 370 + i * 25), BLACK, FONT_SMALL)
    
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
        if 350 <= x <= 550 and 250 <= y <= 330:
            self.game_mode = GameMode.LAWN
            self.reset_game()
            self.state = GameState.PLAYING
        elif 650 <= x <= 850 and 250 <= y <= 330:
            self.game_mode = GameMode.POOL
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
        
        plant_types = [
            'sunflower', 'peashooter', 'wallnut', 'cherrybomb', 'snowpea',
            'twinsunflower', 'repeater', 'threepeater', 'gatlingpea',
            'cabbagepult', 'kernelpult', 'melonpult', 'wintermelon',
            'tallnut', 'spikeweed', 'spikerock', 'jalapeno',
            'potatomine', 'chomper', 'gloomshroom', 'coffeebean',
            'torchwood', 'plantern', 'blover', 'pumpkin',
            'lilypad', 'tanglekelp', 'sea-shroom'
        ]
        start_x = 180
        spacing = 55
        plants_per_row = 14
        
        selector_y_min = SCREEN_HEIGHT - 130
        selector_y_max = SCREEN_HEIGHT - 10
        
        if 160 <= x <= 1180 and selector_y_min <= y <= selector_y_max:
            for i, plant_type in enumerate(plant_types):
                if plant_type not in PLANT_COSTS:
                    continue
                
                row = i // plants_per_row
                col = i % plants_per_row
                px = start_x + col * spacing
                py = selector_y_min + 5 + row * 55
                
                if px <= x <= px + 50 and py <= y <= py + 50:
                    if plant_type in PLANT_COSTS:
                        if (self.sun_count >= PLANT_COSTS[plant_type] and 
                            self.plant_cooldowns.get(plant_type, 0) <= 0):
                            if self.selected_plant == plant_type:
                                self.selected_plant = None
                            else:
                                self.selected_plant = plant_type
                    return
            
            shovel_row = len(plant_types) // plants_per_row
            shovel_col = len(plant_types) % plants_per_row
            if shovel_col == 0:
                shovel_row -= 1
                shovel_col = plants_per_row - 1
            else:
                shovel_col = min(shovel_col, plants_per_row - 1)
            
            shovel_x = start_x + shovel_col * spacing
            shovel_y = selector_y_min + 5 + shovel_row * 55
            
            if shovel_x + 50 > 1150:
                shovel_row = 1 if len(plant_types) <= plants_per_row else 2
                shovel_x = start_x + 13 * spacing
                shovel_y = selector_y_min + 5 + (shovel_row - 1) * 55
            
            if shovel_x <= x <= shovel_x + 50 and shovel_y <= y <= shovel_y + 50:
                if self.selected_plant == 'shovel':
                    self.selected_plant = None
                else:
                    self.selected_plant = 'shovel'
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
                        elif isinstance(plant, TwinSunflower):
                            plant_type_name = 'twinsunflower'
                        elif isinstance(plant, Peashooter):
                            plant_type_name = 'peashooter'
                        elif isinstance(plant, Repeater):
                            plant_type_name = 'repeater'
                        elif isinstance(plant, Threepeater):
                            plant_type_name = 'threepeater'
                        elif isinstance(plant, GatlingPea):
                            plant_type_name = 'gatlingpea'
                        elif isinstance(plant, SnowPea):
                            plant_type_name = 'snowpea'
                        elif isinstance(plant, Wallnut):
                            plant_type_name = 'wallnut'
                        elif isinstance(plant, TallNut):
                            plant_type_name = 'tallnut'
                        elif isinstance(plant, Pumpkin):
                            plant_type_name = 'pumpkin'
                        elif isinstance(plant, Spikeweed):
                            plant_type_name = 'spikeweed'
                        elif isinstance(plant, Spikerock):
                            plant_type_name = 'spikerock'
                        elif isinstance(plant, CherryBomb):
                            plant_type_name = 'cherrybomb'
                        elif isinstance(plant, Jalapeno):
                            plant_type_name = 'jalapeno'
                        elif isinstance(plant, PotatoMine):
                            plant_type_name = 'potatomine'
                        elif isinstance(plant, Chomper):
                            plant_type_name = 'chomper'
                        elif isinstance(plant, GloomShroom):
                            plant_type_name = 'gloomshroom'
                        elif isinstance(plant, CoffeeBean):
                            plant_type_name = 'coffeebean'
                        elif isinstance(plant, Torchwood):
                            plant_type_name = 'torchwood'
                        elif isinstance(plant, Plantern):
                            plant_type_name = 'plantern'
                        elif isinstance(plant, Blover):
                            plant_type_name = 'blover'
                        elif isinstance(plant, CabbagePult):
                            plant_type_name = 'cabbagepult'
                        elif isinstance(plant, KernelPult):
                            plant_type_name = 'kernelpult'
                        elif isinstance(plant, MelonPult):
                            plant_type_name = 'melonpult'
                        elif isinstance(plant, WinterMelon):
                            plant_type_name = 'wintermelon'
                        elif isinstance(plant, LilyPad):
                            plant_type_name = 'lilypad'
                            if plant.top_plant:
                                self.plants.remove(plant.top_plant)
                        elif isinstance(plant, TangleKelp):
                            plant_type_name = 'tanglekelp'
                        elif isinstance(plant, SeaShroom):
                            plant_type_name = 'sea-shroom'
                        
                        if plant_type_name:
                            refund = PLANT_COSTS[plant_type_name] // 2
                            self.sun_count += refund
                        
                        self.plants.remove(plant)
                        self.grid[row][col] = None
                else:
                    if self.selected_plant in PLANT_COSTS:
                        cost = PLANT_COSTS[self.selected_plant]
                        if self.sun_count >= cost:
                            is_pool_mode = self.game_mode == GameMode.POOL
                            pool_rows = POOL_ROWS if is_pool_mode else []
                            is_water_row = row in pool_rows
                            
                            is_aquatic_plant = self.selected_plant in ['lilypad', 'tanglekelp', 'sea-shroom']
                            is_lobber_plant = self.selected_plant in ['cabbagepult', 'kernelpult', 'melonpult', 'wintermelon']
                            is_lily_pad = self.selected_plant == 'lilypad'
                            
                            if is_pool_mode:
                                if is_water_row:
                                    if not is_aquatic_plant:
                                        existing_plant = self.grid[row][col]
                                        if existing_plant is None:
                                            return
                                        if not isinstance(existing_plant, LilyPad):
                                            return
                                        if existing_plant.top_plant is not None:
                                            return
                                else:
                                    if is_aquatic_plant and not is_lobber_plant:
                                        return
                            
                            x_center, y_center = self.get_cell_center(row, col)
                            
                            plant = None
                            
                            if self.selected_plant == 'sunflower':
                                plant = Sunflower(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'twinsunflower':
                                plant = TwinSunflower(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'peashooter':
                                plant = Peashooter(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'repeater':
                                plant = Repeater(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'threepeater':
                                plant = Threepeater(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'gatlingpea':
                                plant = GatlingPea(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'snowpea':
                                plant = SnowPea(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'wallnut':
                                plant = Wallnut(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'tallnut':
                                plant = TallNut(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'pumpkin':
                                plant = Pumpkin(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'spikeweed':
                                plant = Spikeweed(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'spikerock':
                                plant = Spikerock(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'cherrybomb':
                                plant = CherryBomb(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'jalapeno':
                                plant = Jalapeno(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'potatomine':
                                plant = PotatoMine(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'chomper':
                                plant = Chomper(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'gloomshroom':
                                plant = GloomShroom(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'coffeebean':
                                plant = CoffeeBean(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'torchwood':
                                plant = Torchwood(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'plantern':
                                plant = Plantern(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'blover':
                                plant = Blover(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'cabbagepult':
                                plant = CabbagePult(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'kernelpult':
                                plant = KernelPult(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'melonpult':
                                plant = MelonPult(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'wintermelon':
                                plant = WinterMelon(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'lilypad':
                                plant = LilyPad(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'tanglekelp':
                                plant = TangleKelp(x_center, y_center, row, col, self.animation_time)
                            elif self.selected_plant == 'sea-shroom':
                                plant = SeaShroom(x_center, y_center, row, col, self.animation_time)
                            
                            if plant:
                                if self.selected_plant in ['spikeweed', 'spikerock']:
                                    if self.grid[row][col] is not None:
                                        return
                                elif is_pool_mode and is_water_row and not is_aquatic_plant:
                                    existing_plant = self.grid[row][col]
                                    if existing_plant and isinstance(existing_plant, LilyPad):
                                        if existing_plant.top_plant is None:
                                            existing_plant.top_plant = plant
                                            plant.x = existing_plant.x
                                            plant.y = existing_plant.y
                                            plant.row = existing_plant.row
                                            plant.col = existing_plant.col
                                            plant.on_lily_pad = True
                                            self.plants.append(plant)
                                            self.sun_count -= cost
                                            self.plant_cooldowns[self.selected_plant] = PLANT_COOLDOWNS[self.selected_plant]
                                            return
                                    return
                                elif self.grid[row][col] is None:
                                    pass
                                else:
                                    return
                                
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
        current_rows = self.get_current_grid_rows()
        self.plants = []
        self.zombies = []
        self.bullets = []
        self.suns = []
        self.effects = []
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(current_rows)]
        self.sun_count = 100
        self.score = 0
        self.current_wave = 1
        self.selected_plant = None
        self.plant_cooldowns = {plant_type: 0 for plant_type in PLANT_COSTS.keys()}
        self.last_sun_spawn = pygame.time.get_ticks()
        self.animation_time = 0
        self.lawn_mowers = [True] * current_rows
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
