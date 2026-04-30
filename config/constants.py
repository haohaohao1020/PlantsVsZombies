import pygame

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

GRID_COLS = 9
GRID_ROWS = 5
POOL_GRID_ROWS = 7
CELL_WIDTH = 80
CELL_HEIGHT = 90
GRID_OFFSET_X = 120
GRID_OFFSET_Y = 80

POOL_ROWS = [2, 3, 4]
POOL_TOP_GROUND_ROWS = [0, 1]
POOL_BOTTOM_GROUND_ROWS = [5, 6]

WATER_BLUE = (64, 164, 223)
WATER_DARK_BLUE = (41, 128, 185)
WATER_LIGHT_BLUE = (100, 180, 240)
POOL_TILE_GREEN = (76, 175, 80)
POOL_TILE_DARK = (56, 142, 60)

HOUSE_WIDTH = 100

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
LIGHT_GREEN = (144, 238, 144)
DARK_GREEN = (0, 100, 0)
BROWN = (139, 69, 19)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
PINK = (255, 192, 203)
PURPLE = (128, 0, 128)
GRASS_GREEN = (76, 175, 80)
GRASS_DARK = (56, 142, 60)
SUN_YELLOW = (255, 235, 59)
SUN_ORANGE = (255, 193, 7)
DARK_BROWN = (101, 67, 33)
LIGHT_BROWN = (210, 180, 140)
MAGENTA = (255, 0, 255)
DARK_PURPLE = (75, 0, 130)
OLIVE = (128, 128, 0)
TEAL = (0, 128, 128)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
LIME = (0, 255, 0)
NAVY = (0, 0, 128)
MAROON = (128, 0, 0)
DARK_CYAN = (0, 139, 139)
DARK_ORANGE = (255, 140, 0)

PLANT_COSTS = {
    'sunflower': 50,
    'twinsunflower': 150,
    'peashooter': 100,
    'snowpea': 175,
    'repeater': 200,
    'threepeater': 325,
    'cabbagepult': 100,
    'kernelpult': 100,
    'melonpult': 300,
    'wintermelon': 500,
    'gatlingpea': 250,
    'wallnut': 50,
    'tallnut': 125,
    'pumpkin': 125,
    'spikeweed': 100,
    'spikerock': 225,
    'cherrybomb': 150,
    'jalapeno': 125,
    'potatomine': 25,
    'chomper': 150,
    'gloomshroom': 150,
    'coffeebean': 75,
    'torchwood': 175,
    'plantern': 25,
    'blover': 100,
    'lilypad': 25,
    'tanglekelp': 25,
    'sea-shroom': 25,
}

PLANT_NAMES = {
    'sunflower': 'Sunflower',
    'twinsunflower': 'Twin Sunflower',
    'peashooter': 'Peashooter',
    'snowpea': 'Snow Pea',
    'repeater': 'Repeater',
    'threepeater': 'Threepeater',
    'cabbagepult': 'Cabbage-pult',
    'kernelpult': 'Kernel-pult',
    'melonpult': 'Melon-pult',
    'wintermelon': 'Winter Melon',
    'gatlingpea': 'Gatling Pea',
    'wallnut': 'Wall-nut',
    'tallnut': 'Tall-nut',
    'pumpkin': 'Pumpkin',
    'spikeweed': 'Spikeweed',
    'spikerock': 'Spikerock',
    'cherrybomb': 'Cherry Bomb',
    'jalapeno': 'Jalapeno',
    'potatomine': 'Potato Mine',
    'chomper': 'Chomper',
    'gloomshroom': 'Gloom-shroom',
    'coffeebean': 'Coffee Bean',
    'torchwood': 'Torchwood',
    'plantern': 'Plantern',
    'blover': 'Blover',
    'lilypad': 'Lily Pad',
    'tanglekelp': 'Tangle Kelp',
    'sea-shroom': 'Sea-shroom',
}

PLANT_COOLDOWNS = {
    'sunflower': 7500,
    'twinsunflower': 7500,
    'peashooter': 7500,
    'snowpea': 7500,
    'repeater': 7500,
    'threepeater': 7500,
    'cabbagepult': 7500,
    'kernelpult': 7500,
    'melonpult': 7500,
    'wintermelon': 7500,
    'gatlingpea': 50000,
    'wallnut': 30000,
    'tallnut': 30000,
    'pumpkin': 30000,
    'spikeweed': 7500,
    'spikerock': 7500,
    'cherrybomb': 50000,
    'jalapeno': 50000,
    'potatomine': 30000,
    'chomper': 7500,
    'gloomshroom': 7500,
    'coffeebean': 7500,
    'torchwood': 7500,
    'plantern': 7500,
    'blover': 50000,
    'lilypad': 7500,
    'tanglekelp': 30000,
    'sea-shroom': 7500,
}

PLANT_HEALTH = {
    'sunflower': 100,
    'twinsunflower': 100,
    'peashooter': 100,
    'snowpea': 100,
    'repeater': 100,
    'threepeater': 100,
    'cabbagepult': 100,
    'kernelpult': 100,
    'melonpult': 100,
    'wintermelon': 100,
    'gatlingpea': 100,
    'wallnut': 400,
    'tallnut': 800,
    'pumpkin': 400,
    'spikeweed': 200,
    'spikerock': 400,
    'cherrybomb': 100,
    'jalapeno': 100,
    'potatomine': 100,
    'chomper': 100,
    'gloomshroom': 100,
    'coffeebean': 100,
    'torchwood': 300,
    'plantern': 100,
    'blover': 100,
    'lilypad': 100,
    'tanglekelp': 100,
    'sea-shroom': 100,
}

SUN_VALUE = 50
TWIN_SUN_VALUE = 100
SUN_SPAWN_INTERVAL = 10000
SUNFLOWER_SUN_INTERVAL = 24000

POTATO_MINE_ARM_TIME = 15000
CHOMPER_DIGEST_TIME = 42000
JALAPENO_DAMAGE = 1800
GATLING_PEA_SHOOT_COUNT = 4
BUTTER_STUN_DURATION = 4000
BUTTER_CHANCE = 0.25
MELON_SPLASH_DAMAGE = 40
MELON_SPLASH_RADIUS = 60
SPIKEWEED_DAMAGE = 20
SPIKEWEED_INTERVAL = 1000
TIRE_DAMAGE_MULTIPLIER = 3

ZOMBIE_TYPES = {
    'normal': {
        'health': 200, 'speed': 0.3, 'damage': 20, 'name': 'Normal Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'cone': {
        'health': 200, 'armor': 170, 'speed': 0.3, 'damage': 20, 'name': 'Cone Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'bucket': {
        'health': 200, 'armor': 450, 'speed': 0.3, 'damage': 20, 'name': 'Bucket Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'pogo': {
        'health': 200, 'speed': 0.5, 'damage': 20, 'name': 'Pogo Zombie',
        'is_jumping': True, 'jump_count': -1, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'football': {
        'health': 700, 'speed': 0.5, 'damage': 20, 'name': 'Football Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'dancing': {
        'health': 200, 'speed': 0.3, 'damage': 20, 'name': 'Dancing Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'can_summon': True, 'summon_count': 4, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'backup_dancer': {
        'health': 200, 'speed': 0.3, 'damage': 20, 'name': 'Backup Dancer',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'balloon': {
        'health': 200, 'speed': 0.4, 'damage': 20, 'name': 'Balloon Zombie',
        'is_jumping': False, 'can_fly': True, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'newspaper': {
        'health': 200, 'armor': 150, 'speed': 0.3, 'damage': 20, 'name': 'Newspaper Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'rage_speed': 0.8, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'screen_door': {
        'health': 200, 'armor': 600, 'speed': 0.3, 'damage': 20, 'name': 'Screen Door Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'invisible': {
        'health': 200, 'speed': 0.3, 'damage': 20, 'name': 'Invisible Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': True,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'digger': {
        'health': 350, 'speed': 0.3, 'damage': 20, 'name': 'Digger Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': True, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'yeti': {
        'health': 400, 'speed': 0.25, 'damage': 20, 'name': 'Yeti Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 200
    },
    'catapult': {
        'health': 1200, 'speed': 0.15, 'damage': 20, 'name': 'Catapult Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': True, 'is_bungee': False,
        'can_shoot': True, 'shoot_damage': 300, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'gargantuar': {
        'health': 2000, 'speed': 0.2, 'damage': 200, 'name': 'Gargantuar',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': True, 'is_bungee': False,
        'carries_imp': True, 'crush_damage': 500, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'imp': {
        'health': 100, 'speed': 0.5, 'damage': 20, 'name': 'Imp',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'bungee': {
        'health': 200, 'speed': 0.0, 'damage': 0, 'name': 'Bungee Zombie',
        'is_jumping': False, 'can_fly': True, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': True,
        'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'ice': {
        'health': 350, 'speed': 0.35, 'damage': 20, 'name': 'Ice Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': True, 'fire_resist': False, 'fire_vulnerable': True, 'sun_drop': 0
    },
    'fire': {
        'health': 350, 'speed': 0.35, 'damage': 25, 'name': 'Fire Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'ice_resist': False, 'fire_resist': True, 'burn_damage': 5, 'sun_drop': 0
    },
    'ducky': {
        'health': 200, 'speed': 0.4, 'damage': 20, 'name': 'Ducky Tube Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'is_aquatic': True, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'snorkel': {
        'health': 200, 'speed': 0.35, 'damage': 20, 'name': 'Snorkel Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'is_aquatic': True, 'is_submerged': True, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
    'dolphin': {
        'health': 200, 'speed': 0.5, 'damage': 20, 'name': 'Dolphin Rider Zombie',
        'is_jumping': False, 'can_fly': False, 'is_invisible': False,
        'is_miner': False, 'is_crushing': False, 'is_bungee': False,
        'is_aquatic': True, 'can_jump_over_plants': True, 'ice_resist': False, 'fire_resist': False, 'sun_drop': 0
    },
}

WAVE_CONFIG = [
    {'wave': 1, 'phase': 'early', 'zombies': [{'type': 'normal', 'count': 3}], 'interval': 8000},
    {'wave': 2, 'phase': 'early', 'zombies': [{'type': 'normal', 'count': 5}], 'interval': 7000},
    {'wave': 3, 'phase': 'early', 'zombies': [{'type': 'normal', 'count': 4}, {'type': 'cone', 'count': 2}], 'interval': 6000},
    {'wave': 4, 'phase': 'early', 'zombies': [{'type': 'normal', 'count': 3}, {'type': 'cone', 'count': 4}], 'interval': 5000},
    {'wave': 5, 'phase': 'early', 'zombies': [{'type': 'normal', 'count': 3}, {'type': 'cone', 'count': 3}, {'type': 'bucket', 'count': 2}], 'interval': 4000},
    
    {'wave': 6, 'phase': 'mid', 'zombies': [{'type': 'normal', 'count': 4}, {'type': 'cone', 'count': 3}, {'type': 'bucket', 'count': 2}, {'type': 'pogo', 'count': 2}], 'interval': 3500},
    {'wave': 7, 'phase': 'mid', 'zombies': [{'type': 'cone', 'count': 4}, {'type': 'bucket', 'count': 3}, {'type': 'football', 'count': 2}], 'interval': 3500},
    {'wave': 8, 'phase': 'mid', 'zombies': [{'type': 'bucket', 'count': 3}, {'type': 'pogo', 'count': 3}, {'type': 'dancing', 'count': 1}], 'interval': 3000},
    {'wave': 9, 'phase': 'mid', 'zombies': [{'type': 'pogo', 'count': 4}, {'type': 'football', 'count': 2}, {'type': 'dancing', 'count': 1}], 'interval': 3000},
    {'wave': 10, 'phase': 'mid', 'zombies': [{'type': 'football', 'count': 3}, {'type': 'dancing', 'count': 2}], 'interval': 2500},
    
    {'wave': 11, 'phase': 'late', 'zombies': [{'type': 'bucket', 'count': 4}, {'type': 'football', 'count': 2}, {'type': 'balloon', 'count': 3}], 'interval': 3000},
    {'wave': 12, 'phase': 'late', 'zombies': [{'type': 'pogo', 'count': 4}, {'type': 'balloon', 'count': 3}, {'type': 'digger', 'count': 2}], 'interval': 2500},
    {'wave': 13, 'phase': 'late', 'zombies': [{'type': 'football', 'count': 3}, {'type': 'invisible', 'count': 3}, {'type': 'catapult', 'count': 1}], 'interval': 2500},
    {'wave': 14, 'phase': 'late', 'zombies': [{'type': 'balloon', 'count': 4}, {'type': 'digger', 'count': 2}, {'type': 'catapult', 'count': 2}], 'interval': 2000},
    {'wave': 15, 'phase': 'late', 'zombies': [{'type': 'invisible', 'count': 3}, {'type': 'catapult', 'count': 2}, {'type': 'gargantuar', 'count': 1}], 'interval': 2000},
    
    {'wave': 16, 'phase': 'end', 'zombies': [{'type': 'football', 'count': 3}, {'type': 'gargantuar', 'count': 2}, {'type': 'bungee', 'count': 2}], 'interval': 2000},
    {'wave': 17, 'phase': 'end', 'zombies': [{'type': 'balloon', 'count': 4}, {'type': 'gargantuar', 'count': 2}, {'type': 'ice', 'count': 3}, {'type': 'fire', 'count': 3}], 'interval': 1800},
    {'wave': 18, 'phase': 'end', 'zombies': [{'type': 'invisible', 'count': 3}, {'type': 'digger', 'count': 3}, {'type': 'gargantuar', 'count': 2}, {'type': 'bungee', 'count': 3}], 'interval': 1800},
    {'wave': 19, 'phase': 'end', 'zombies': [{'type': 'football', 'count': 4}, {'type': 'catapult', 'count': 3}, {'type': 'gargantuar', 'count': 3}, {'type': 'ice', 'count': 4}, {'type': 'fire', 'count': 4}], 'interval': 1500},
    {'wave': 20, 'phase': 'end', 'zombies': [{'type': 'gargantuar', 'count': 4}, {'type': 'catapult', 'count': 3}, {'type': 'bungee', 'count': 4}, {'type': 'ice', 'count': 5}, {'type': 'fire', 'count': 5}], 'interval': 1200},
]

TOTAL_WAVES = len(WAVE_CONFIG)

BULLET_DAMAGE = {
    'pea': 20,
    'snow_pea': 20,
    'fire_pea': 40,
    'cabbage': 40,
    'kernel': 20,
    'butter': 40,
    'melon': 80,
    'winter_melon': 80,
}

pygame.font.init()

def get_font(size):
    try:
        font = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", size)
        return font
    except:
        try:
            font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", size)
            return font
        except:
            return pygame.font.Font(None, size)

FONT_SMALL = None
FONT_MEDIUM = None
FONT_LARGE = None
FONT_TITLE = None

def init_fonts():
    global FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_TITLE
    FONT_SMALL = get_font(16)
    FONT_MEDIUM = get_font(24)
    FONT_LARGE = get_font(36)
    FONT_TITLE = get_font(64)
