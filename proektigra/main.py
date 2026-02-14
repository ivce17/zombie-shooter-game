import pygame
import random
import math
import time

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie  Shooter")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Clock and FPS
clock = pygame.time.Clock()
FPS = 60

# Load player image
player_image = pygame.image.load('player_image.png')
player_image = pygame.transform.scale(player_image, (50, 50))  # Scale to player size

# Load zombie sprite sheets (replace these with your own paths)
zombie_sprites = {
    1: [pygame.transform.scale(pygame.image.load('zombie1.png'), (50, 50)),
        pygame.transform.scale(pygame.image.load('zombie1.png'), (50, 50))],
    2: [pygame.transform.scale(pygame.image.load('zombie2.png'), (50, 50)),
        pygame.transform.scale(pygame.image.load('zombie2.png'), (50, 50))],
    3: [pygame.transform.scale(pygame.image.load('zombie3.png'), (100, 100)),
        pygame.transform.scale(pygame.image.load('zombie3.png'), (100, 100))]
}

# Sound effects (replace these with actual sound files)
shoot_sound = pygame.mixer.Sound('shoot.wav')
reload_sound = pygame.mixer.Sound('reload.wav')
zombie_hit_sound = pygame.mixer.Sound('zombie_hit.wav')

# Player properties
player_pos = [WIDTH // 2, HEIGHT // 2]
player_size = 50
player_speed = 5
player_angle = 0
player_health = 100

# Ammo properties
max_ammo = 30
ammo = max_ammo
reload_time = 3  # Time to reload in seconds
last_shot_time = 0
reloading = False
reload_timer = 0

# Bullet properties
bullets = []
bullet_speed = 10
bullet_size = 5

# Zombie properties and levels
zombies = []
current_level = 1
levels = {
    1: {'zombies': 10, 'maze': [(200, 100, 400, 20), (100, 300, 600, 20), (300, 500, 200, 20)]},
    2: {'zombies': 15, 'maze': [(100, 150, 600, 20), (200, 350, 400, 20), (50, 450, 700, 20)]},
    3: {'zombies': 20, 'maze': [(150, 100, 500, 20), (300, 250, 200, 20), (100, 400, 600, 20)]},
    4: {'zombies': 25, 'maze': [(50, 100, 700, 20), (200, 300, 400, 20), (150, 500, 500, 20)]},
    5: {'zombies': 30, 'maze': [(100, 200, 600, 20), (250, 350, 300, 20), (150, 500, 500, 20)]},
}
zombie_levels = {
    1: {'color': GREEN, 'health': 1, 'speed': 1},
    2: {'color': (0, 128, 0), 'health': 2, 'speed': 0.8},
    3: {'color': RED, 'health': 3, 'speed': 2},
}

# Fonts
font = pygame.font.SysFont("Arial", 24)

# Score and level tracking
score = 0
zombies_remaining = levels[current_level]['zombies']

# Zombie animation control
zombie_frame = 0
frame_delay = 10  # Change frame every 10 frames
frame_count = 0

# Variable to track win condition
won = False

# Spawn zombies for the current level
def spawn_zombies(level):
    global zombies_remaining
    zombies.clear()
    for _ in range(levels[level]['zombies']):
        while True:
            x, y = random.randint(0, WIDTH - player_size), random.randint(0, HEIGHT - player_size)
            zombie_rect = pygame.Rect(x, y, player_size, player_size)
            if not any(zombie_rect.colliderect(pygame.Rect(*wall)) for wall in levels[level]['maze']):
                break
        level_choice = random.choice(list(zombie_levels.keys()))
        zombies.append({
            'pos': [x, y],
            'level': level_choice,
            'health': zombie_levels[level_choice]['health'],
            'last_move_time': time.time(),
        })
    zombies_remaining = len(zombies)

spawn_zombies(current_level)

# Check collision with walls
def check_collision(pos, size, walls):
    rect = pygame.Rect(pos[0], pos[1], size, size)
    return any(rect.colliderect(pygame.Rect(*wall)) for wall in walls)

# Check if player is within the border
def check_border(pos):
    return 0 <= pos[0] <= WIDTH - player_size and 0 <= pos[1] <= HEIGHT - player_size

# Main game loop
running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x, mouse_y = event.pos
                if 10 <= mouse_x <= 40 and 10 <= mouse_y <= 40:
                    running = False

    # Update player rotation based on mouse position
    mouse_x, mouse_y = pygame.mouse.get_pos()
    delta_x = mouse_x - (player_pos[0] + player_size // 2)
    delta_y = mouse_y - (player_pos[1] + player_size // 2)
    player_angle = math.degrees(math.atan2(delta_y, delta_x))

    # Update player movement
    keys = pygame.key.get_pressed()
    new_pos = player_pos[:]
    if keys[pygame.K_w]:
        new_pos[1] -= player_speed
    if keys[pygame.K_s]:
        new_pos[1] += player_speed
    if keys[pygame.K_a]:
        new_pos[0] -= player_speed
    if keys[pygame.K_d]:
        new_pos[0] += player_speed
    if check_border(new_pos):
        player_pos = new_pos

    # Handle shooting bullets
    if pygame.mouse.get_pressed()[0]:
        if ammo > 0 and not reloading:
            if time.time() - last_shot_time > 0.2:
                bullets.append({
                    'pos': [player_pos[0] + player_size // 2, player_pos[1] + player_size // 2],
                    'angle': player_angle,
                })
                ammo -= 1
                last_shot_time = time.time()
                shoot_sound.play()

    # Reloading logic
    if ammo == 0 and not reloading:
        reloading = True
        reload_timer = time.time()
        reload_sound.play()
    if reloading:
        if time.time() - reload_timer > reload_time:
            ammo = max_ammo
            reloading = False

    # Update bullets
    for bullet in bullets[:]:
        bullet['pos'][0] += bullet_speed * math.cos(math.radians(bullet['angle']))
        bullet['pos'][1] += bullet_speed * math.sin(math.radians(bullet['angle']))
        if bullet['pos'][0] < 0 or bullet['pos'][0] > WIDTH or bullet['pos'][1] < 0 or bullet['pos'][1] > HEIGHT:
            bullets.remove(bullet)
    # Draw bullets
    for bullet in bullets:
        pygame.draw.circle(screen, BLACK, (int(bullet['pos'][0]), int(bullet['pos'][1])), bullet_size)

    # Update zombies
    for zombie in zombies[:]:
        delta_x = player_pos[0] - zombie['pos'][0]
        delta_y = player_pos[1] - zombie['pos'][1]
        distance = math.sqrt(delta_x ** 2 + delta_y ** 2)
        if distance != 0:
            direction_x = delta_x / distance
            direction_y = delta_y / distance
            new_zombie_pos = [
                zombie['pos'][0] + direction_x * zombie_levels[zombie['level']]['speed'],
                zombie['pos'][1] + direction_y * zombie_levels[zombie['level']]['speed'],
            ]
            zombie_rect = pygame.Rect(new_zombie_pos[0], new_zombie_pos[1], player_size, player_size)
            if not any(zombie_rect.colliderect(pygame.Rect(*wall)) for wall in levels[current_level]['maze']):
                zombie['pos'] = new_zombie_pos
                zombie['last_move_time'] = time.time()
        zombie_rect = pygame.Rect(zombie['pos'][0], zombie['pos'][1], player_size, player_size)
        player_rect = pygame.Rect(player_pos[0], player_pos[1], player_size, player_size)
        if zombie_rect.colliderect(player_rect):
            player_health -= 1
            if player_health <= 0:
                running = False
        for bullet in bullets[:]:
            bullet_rect = pygame.Rect(bullet['pos'][0], bullet['pos'][1], bullet_size, bullet_size)
            if bullet_rect.colliderect(zombie_rect):
                zombie['health'] -= 1
                bullets.remove(bullet)
                if zombie['health'] <= 0:
                    zombies.remove(zombie)
                    zombies_remaining -= 1
                    zombie_hit_sound.play()
                break

    # Animate zombies
    frame_count += 1
    if frame_count % frame_delay == 0:
        zombie_frame = (zombie_frame + 1) % len(zombie_sprites[zombie['level']])
    # Draw zombies with animation
    for zombie in zombies:
        level = zombie['level']
        zombie_image = zombie_sprites[level][zombie_frame]
        screen.blit(zombie_image, (zombie['pos'][0], zombie['pos'][1]))

    # Draw player image
    screen.blit(player_image, (player_pos[0], player_pos[1]))

    # Draw maze walls (black)
    for wall in levels[current_level]['maze']:
        pygame.draw.rect(screen, BLACK, wall)

    # Check if all zombies are defeated
    if zombies_remaining <= 0:
        current_level += 1
        if current_level > len(levels):
            won = True
            running = False
        else:
            spawn_zombies(current_level)

    # Draw HUD
    health_percentage = (player_health / 100) * 100
    health_text = font.render(f"Health: {int(health_percentage)}%", True, BLACK)
    screen.blit(health_text, (WIDTH - 200, 40))
    level_text = font.render(f"Level: {current_level}", True, BLACK)
    screen.blit(level_text, (10, 40))
    score_text = font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (10, 70))
    ammo_text = font.render(f"Ammo: {ammo}/{max_ammo}", True, BLACK)
    screen.blit(ammo_text, (WIDTH - 200, 70))
    # Draw X button
    pygame.draw.rect(screen, RED, (10, 10, 30, 30))
    close_button_text = font.render("X", True, RED)
    screen.blit(close_button_text, (17, 13))
    # Draw border (black)
    pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, HEIGHT), 10)

    pygame.display.flip()
    clock.tick(FPS)

# End-of-game message
if 'won' in globals() and won:
    screen.fill(BLACK)
    big_font = pygame.font.SysFont("Arial", 70)
    win_text = big_font.render("Congratulations! You won all the levels!", True, GREEN)
    screen.blit(win_text, (WIDTH//2 - win_text.get_width()//2, HEIGHT//2 - win_text.get_height()//2))
    pygame.display.flip()
    pygame.time.wait(5000)
else:
    screen.fill(BLACK)
    game_over_text = font.render("GAME OVER", True, RED)
    score_text = font.render(f"Final Score: {score}", True, BLACK)
    screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 + 10))
    pygame.display.flip()
    pygame.time.wait(3000)

pygame.quit()
