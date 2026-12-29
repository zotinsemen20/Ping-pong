import pygame
import sys

pygame.init()

# --- Настройки ---
WIDTH, HEIGHT = 800, 500
FPS = 60
PADDLE_W, PADDLE_H = 12, 90
BALL_SIZE = 14
PADDLE_SPEED = 6
AI_SPEED = 5
WIN_SCORE = 5  # до скольких очков играем

WHITE = (255, 255, 255)
DARK = (30, 30, 40)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Пинг-понг")
clock = pygame.time.Clock()
font_big = pygame.font.SysFont("arial", 48, bold=True)
font_small = pygame.font.SysFont("arial", 24)

class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PADDLE_W, PADDLE_H)
        self.speed = 0

    def move(self):
        self.rect.y += self.speed
        self.rect.y = max(0, min(HEIGHT - PADDLE_H, self.rect.y))

    def draw(self):
        pygame.draw.rect(screen, WHITE, self.rect)

class Ball:
    def __init__(self):
        self.reset()

    def reset(self, direction=1):
        self.rect = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2,
                                HEIGHT // 2 - BALL_SIZE // 2,
                                BALL_SIZE, BALL_SIZE)
        self.vx = direction * 5
        self.vy = 4 * (1 if pygame.time.get_ticks() % 2 else -1)  # случайно вверх/вниз

    def move(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        # отскок от верха и низа
        if self.rect.top <= 0 or self.rect.bottom >= HEIGHT:
            self.vy = -self.vy

    def draw(self):
        pygame.draw.ellipse(screen, WHITE, self.rect)

player = Paddle(WIDTH - 30, HEIGHT // 2 - PADDLE_H // 2)   # правая ракетка — игрок
ai = Paddle(18, HEIGHT // 2 - PADDLE_H // 2)               # левая — компьютер
ball = Ball()
score_player = score_ai = 0
game_over = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                player.speed = -PADDLE_SPEED
            if event.key == pygame.K_DOWN:
                player.speed = PADDLE_SPEED
        if event.type == pygame.KEYUP:
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                player.speed = 0

    if not game_over:
        player.move()
        ball.move()

        # простая логика компьютера: следует за мячом
        if ai.rect.centery < ball.rect.centery and ai.rect.bottom < HEIGHT:
            ai.rect.y += AI_SPEED
        elif ai.rect.centery > ball.rect.centery and ai.rect.top > 0:
            ai.rect.y -= AI_SPEED

        # столкновение с ракетками
        if ball.rect.colliderect(player.rect) and ball.vx > 0:
            ball.vx = -ball.vx
        if ball.rect.colliderect(ai.rect) and ball.vx < 0:
            ball.vx = -ball.vx

        # очки
        if ball.rect.right >= WIDTH:      # мяч ушёл вправо — очко компьютеру
            score_ai += 1
            ball.reset(direction=1)
        if ball.rect.left <= 0:           # мяч ушёл влево — очко игроку
            score_player += 1
            ball.reset(direction=-1)

        if score_player >= WIN_SCORE or score_ai >= WIN_SCORE:
            game_over = True

    # --- Отрисовка ---
    screen.fill(DARK)
    pygame.draw.aaline(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT))
    player.draw()
    ai.draw()
    ball.draw()

    text = font_big.render(f"{score_ai}   {score_player}", True, WHITE)
    screen.blit(text, text.get_rect(center=(WIDTH // 2, 40)))

    if game_over:
        winner = "ВЫ ПОБЕДИЛИ!" if score_player > score_ai else "ПОБЕДИЛ КОМПЬЮТЕР"
        msg = font_small.render(winner + "  —  нажмите R для рестарта", True, WHITE)
        screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))
        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:  # рестарт
            score_player = score_ai = 0
            game_over = False
            ball.reset()

    pygame.display.flip()
    clock.tick(FPS)
