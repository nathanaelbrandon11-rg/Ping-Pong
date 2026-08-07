import pygame
import random

pygame.init()

# --------------------
# SETTINGS
# --------------------
WIDTH, HEIGHT = 1000, 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)

BALL_SPEED = 17
BALL_SIZE = 44
PADDLE_SPEED = 16
AI_SPEED = 10
AI_DIFFICULTY = 1

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Retro Pong")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 40)

# True = AI
# False = 2 Players
AI_MODE = True


# --------------------
# PADDLE
# --------------------
class Paddle:
    def __init__(self, x, y):
        self.image = pygame.image.load("paddle.png").convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))

    def move_up(self, speed=PADDLE_SPEED):
        self.rect.y -= speed

    def move_down(self, speed=PADDLE_SPEED):
        self.rect.y += speed

        # Keep inside screen
        self.rect.y = max(0, self.rect.y)
        self.rect.y = min(HEIGHT - self.rect.height, self.rect.y)

    def draw(self, surface):
        surface.blit(self.image, self.rect)


# --------------------
# BALL
# --------------------
class Ball:
    def __init__(self):
        self.image = pygame.image.load("ball.png").convert_alpha()
        self.image = pygame.transform.smoothscale(self.image, (BALL_SIZE, BALL_SIZE))
        self.rect = self.image.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.reset()

    def reset(self):
        self.rect.center = (WIDTH//2, HEIGHT//2)

        direction = random.choice([-1, 1])

        self.vx = BALL_SPEED * direction
        self.vy = random.choice([-5, -4, -3, 3, 4, 5])

    def update(self):

        self.rect.x += self.vx
        self.rect.y += self.vy

        # Bounce top/bottom
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy *= -1

        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy *= -1

    def draw(self, surface):
        surface.blit(self.image, self.rect)


# --------------------
# GAME OBJECTS
# --------------------
left_paddle = Paddle(50, HEIGHT//2)
right_paddle = Paddle(WIDTH-50, HEIGHT//2)

ball = Ball()

left_score = 0
right_score = 0


# --------------------
# MAIN LOOP
# --------------------
running = True

while running:

    clock.tick(FPS)

    # --------------------
    # EVENTS
    # --------------------
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Toggle AI
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_TAB:
                AI_MODE = not AI_MODE

    keys = pygame.key.get_pressed()

    # --------------------
    # LEFT PLAYER (W/S)
    # --------------------
    if keys[pygame.K_w]:
        left_paddle.move_up()

    if keys[pygame.K_s]:
        left_paddle.move_down()

    # --------------------
    # RIGHT SIDE
    # --------------------
    if AI_MODE:

        # AI follows ball with adjustable difficulty
        ai_speed = AI_SPEED + AI_DIFFICULTY
        ai_margin = max(8, 24 - AI_DIFFICULTY * 2)

        if ball.rect.centery < right_paddle.rect.centery - ai_margin:
            right_paddle.move_up(ai_speed)

        elif ball.rect.centery > right_paddle.rect.centery + ai_margin:
            right_paddle.move_down(ai_speed)

    else:
        # Arrow keys
        if keys[pygame.K_UP]:
            right_paddle.move_up()

        if keys[pygame.K_DOWN]:
            right_paddle.move_down()

    # --------------------
    # BALL
    # --------------------
    ball.update()

    # Paddle collisions
    if ball.rect.colliderect(left_paddle.rect):

        ball.rect.left = left_paddle.rect.right
        ball.vx = abs(ball.vx)

        offset = (
            ball.rect.centery - left_paddle.rect.centery
        ) / (left_paddle.rect.height / 2)

        ball.vy = offset * BALL_SPEED

    if ball.rect.colliderect(right_paddle.rect):

        ball.rect.right = right_paddle.rect.left
        ball.vx = -abs(ball.vx)

        offset = (
            ball.rect.centery - right_paddle.rect.centery
        ) / (right_paddle.rect.height / 2)

        ball.vy = offset * BALL_SPEED

    # --------------------
    # SCORE
    # --------------------
    if ball.rect.left <= 0:
        right_score += 1
        ball.reset()

    if ball.rect.right >= WIDTH:
        left_score += 1
        ball.reset()

    # --------------------
    # DRAW
    # --------------------
    screen.fill(BLACK)

    pygame.draw.line(screen, WHITE, (WIDTH//2, 0), (WIDTH//2, HEIGHT), 3)

    left_paddle.draw(screen)
    right_paddle.draw(screen)
    ball.draw(screen)

    score_text = font.render(f"{left_score} : {right_score}", True, WHITE)
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))

    mode = "AI" if AI_MODE else "2 PLAYER"
    mode_text = pygame.font.SysFont("Arial", 24).render(
        f"Mode: {mode} (TAB to switch)",
        True,
        WHITE,
    )
    difficulty_text = pygame.font.SysFont("Arial", 24).render(
        f"AI Difficulty: {AI_DIFFICULTY}",
        True,
        WHITE,
    )

    screen.blit(mode_text, (20, 20))
    screen.blit(difficulty_text, (20, 48))

    pygame.display.flip()

pygame.quit()