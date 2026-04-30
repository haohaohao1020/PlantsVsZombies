import sys
import traceback

try:
    import pygame
    pygame.init()
    print("Pygame initialized")
    
    screen = pygame.display.set_mode((800, 600))
    print("Window created")
    
    pygame.display.set_caption("Test")
    clock = pygame.time.Clock()
    
    running = True
    frame_count = 0
    while running and frame_count < 100:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        screen.fill((135, 206, 235))
        pygame.display.flip()
        clock.tick(60)
        frame_count += 1
    
    print(f"Test completed, {frame_count} frames")
    pygame.quit()
    
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()
    sys.exit(1)
