import pygame

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

GRID_COLS = 9
GRID_ROWS = 5
CELL_WIDTH = 80
CELL_HEIGHT = 90
GRID_OFFSET_X = 120
GRID_OFFSET_Y = 80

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

PLANT_COSTS = {
    'sunflower': 50,
    'peashooter': 100,
    'wallnut': 50,
    'cherrybomb': 150,
    'snowpea': 175,
}

PLANT_NAMES = {
    'sunflower': 'Sunflower',
    'peashooter': 'Peashooter',
    'wallnut': 'Wall-nut',
    'cherrybomb': 'Cherry Bomb',
    'snowpea': 'Snow Pea',
}

PLANT_COOLDOWNS = {
    'sunflower': 7500,
    'peashooter': 7500,
    'wallnut': 30000,
    'cherrybomb': 50000,
    'snowpea': 7500,
}

SUN_VALUE = 50
SUN_SPAWN_INTERVAL = 10000
SUNFLOWER_SUN_INTERVAL = 24000

ZOMBIE_TYPES = {
    'normal': {'health': 200, 'speed': 0.3, 'damage': 20, 'name': 'Normal Zombie'},
    'cone': {'health': 370, 'speed': 0.3, 'damage': 20, 'name': 'Cone Zombie'},
    'bucket': {'health': 650, 'speed': 0.3, 'damage': 20, 'name': 'Bucket Zombie'},
}

WAVE_CONFIG = [
    {'wave': 1, 'zombies': [{'type': 'normal', 'count': 3}], 'interval': 8000},
    {'wave': 2, 'zombies': [{'type': 'normal', 'count': 5}], 'interval': 7000},
    {'wave': 3, 'zombies': [{'type': 'normal', 'count': 4}, {'type': 'cone', 'count': 2}], 'interval': 6000},
    {'wave': 4, 'zombies': [{'type': 'normal', 'count': 3}, {'type': 'cone', 'count': 4}], 'interval': 5000},
    {'wave': 5, 'zombies': [{'type': 'normal', 'count': 3}, {'type': 'cone', 'count': 3}, {'type': 'bucket', 'count': 2}], 'interval': 4000},
]

TOTAL_WAVES = len(WAVE_CONFIG)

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
