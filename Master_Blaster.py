import pygame
import random

# Initialize Pygame
pygame.init()
pygame.mixer.init()  # for sounds

# Screen setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Master-Blaster")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
RED = (200, 50, 50)
GREEN = (0, 255, 0)

# Load assets (image or sound)
def load_asset(file, kind):
    try:
        if kind == "image":
            img = pygame.image.load(file).convert()
            return pygame.transform.scale(img, (WIDTH, HEIGHT))
        if kind == "sound":
            return pygame.mixer.Sound(file)
    except:
        print(f"Warning: {file} not found")
        return None

background = load_asset("black_background.png", "image")
bullet_sound = load_asset("Bullet_Shooting_Sound.wav", "sound")

# Player class
class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 25, 550, 50, 20)  # starting position
        self.speed = 7  # movement speed

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and self.rect.left > 0:       # move left
            self.rect.x -= self.speed
        if keys[pygame.K_d] and self.rect.right < WIDTH:  # move right
            self.rect.x += self.speed

    def draw(self):
        pygame.draw.rect(screen, BLUE, self.rect)  # draw player

    def shoot(self):
        if bullet_sound:
            bullet_sound.play()  # play shooting sound
        return Bullet(self.rect.centerx, self.rect.top)  # create bullet

# Bullet class
class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 2, y, 4, 10)  # bullet size
        self.speed = 10

    def move(self):
        self.rect.y -= self.speed  # move bullet up

    def draw(self):
        pygame.draw.rect(screen, YELLOW, self.rect)  # draw bullet

# Enemy class
class Enemy:
    def __init__(self):
        self.kind = random.choice([1, 1, 2, 3])  # single, double, triple block
        self.rect = pygame.Rect(
            random.randint(0, WIDTH - 30 * self.kind),
            random.randint(50, 150),
            30 * self.kind,
            30
        )
        self.speed_x = random.choice([-4, 4])  # horizontal speed
        self.drop_speed = 0.3  # downward speed

    def move(self):
        self.rect.x += self.speed_x
        self.rect.y += self.drop_speed
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.speed_x *= -1  # bounce off walls

    def draw(self):
        for i in range(self.kind):
            block = pygame.Rect(self.rect.x + i * 30, self.rect.y, 30, 30)
            pygame.draw.rect(screen, PURPLE, block)
            pygame.draw.rect(screen, BLACK, block, 1)  # outline

# Get player name
def get_name():
    name = ""
    while True:
        if background:
            screen.blit(background, (0, 0))
        else:
            screen.fill(BLACK)

        screen.blit(font.render("Enter your name:", True, WHITE), (300, 200))
        screen.blit(font.render(name + "|", True, YELLOW), (300, 250))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name.strip():
                    return name  # finished entering name
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]  # delete last character
                elif len(name) < 15 and event.unicode.isprintable():
                    name += event.unicode  # add character

# Initialize game variables
player = Player()
bullets = []
enemies = [Enemy() for _ in range(5)]
score = 0
player_name = get_name()  # ask for name at start
start_time = pygame.time.get_ticks()

# Main game loop
while True:
    elapsed = (pygame.time.get_ticks() - start_time) // 1000
    if elapsed >= 120:  # end game after 2 minutes
        break

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            bullets.append(player.shoot())  # shoot bullet

    # Player movement
    player.move()

    # Bullet movement
    for b in bullets[:]:
        b.move()
        if b.rect.bottom < 0:
            bullets.remove(b)  # remove bullet if off screen

    # Enemy movement & collision
    for e in enemies[:]:
        e.move()
        for b in bullets[:]:
            if e.rect.colliderect(b.rect):  # bullet hits enemy
                score += e.kind * 10
                enemies.remove(e)
                bullets.remove(b)
                enemies.append(Enemy())  # spawn new enemy
                break

    # Drawing
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill(BLACK)

    player.draw()
    for b in bullets:
        b.draw()
    for e in enemies:
        e.draw()

    # Display score and timer
    screen.blit(font.render(f"Score: {score}", True, RED), (WIDTH - 150, 10))
    screen.blit(font.render(f"Time Left: {120 - elapsed}s", True, WHITE), (WIDTH // 2 - 70, 10))

    pygame.display.flip()
    clock.tick(60)

# Game Over Screen
if background:
    screen.blit(background, (0, 0))
else:
    screen.fill(BLACK)

texts = [f"Well played, {player_name}!", f"Your final score: {score}", "Press Q to Quit"]
colors = [WHITE, YELLOW, GREEN]
offsets = [-50, 0, 50]

# Draw final texts centered
for t, c, off in zip(texts, colors, offsets):
    img = font.render(t, True, c)
    screen.blit(img, ((WIDTH - img.get_width()) // 2, HEIGHT // 2 + off))

pygame.display.flip()

# Wait for quit
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
            pygame.quit()
            quit()