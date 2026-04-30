import pygame
from constants import get_font, GREEN, YELLOW, RED, BLACK

def draw_text(surface, text, pos, color, font):
    if font is None:
        font = get_font(24)
    text_surface = font.render(str(text), True, color)
    text_rect = text_surface.get_rect(topleft=pos)
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_text_centered(surface, text, pos, color, font):
    if font is None:
        font = get_font(24)
    text_surface = font.render(str(text), True, color)
    text_rect = text_surface.get_rect(center=pos)
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_button(surface, text, pos, size, bg_color, border_color, text_color, font):
    if font is None:
        font = get_font(24)
    x, y = pos
    w, h = size
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, bg_color, rect, border_radius=5)
    pygame.draw.rect(surface, border_color, rect, 2, border_radius=5)
    draw_text_centered(surface, text, (x + w // 2, y + h // 2), text_color, font)
    return rect

def draw_health_bar(surface, x, y, current_health, max_health, width=40, height=6):
    ratio = max(0, current_health / max_health)
    bg_rect = pygame.Rect(x - width // 2, y, width, height)
    pygame.draw.rect(surface, RED, bg_rect)
    
    if ratio > 0:
        health_rect = pygame.Rect(x - width // 2, y, int(width * ratio), height)
        if ratio > 0.5:
            color = GREEN
        elif ratio > 0.25:
            color = YELLOW
        else:
            color = RED
        pygame.draw.rect(surface, color, health_rect)
    
    pygame.draw.rect(surface, BLACK, bg_rect, 1)
