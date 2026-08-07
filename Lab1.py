import pygame


window_width = 800
window_height = 600

background_color = (0, 0, 0)
window = pygame.display.set_mode((window_width, window_height))


platform_x = 200
platform_y = 330

window.fill(background_color)
clock = pygame.time.Clock()



while True:
    clock.tick(60)  # Limit to 60 FPS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
    
    pygame.display.update()



