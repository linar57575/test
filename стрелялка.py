import random
import sys
import pygame

# Инициализация pygame
pygame.init()

# Настройки окна
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Простая стрелялка")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 28)
big_font = pygame.font.SysFont("arial", 52)

# Цвета
BLACK = (15, 15, 25)
WHITE = (255, 255, 255)
CYAN = (0, 220, 255)
RED = (255, 70, 70)
YELLOW = (255, 230, 60)


def reset_game():
    player = pygame.Rect(WIDTH // 2 - 25, HEIGHT - 70, 50, 40)
    bullets = []
    enemies = []
    score = 0
    spawn_timer = 0
    return player, bullets, enemies, score, spawn_timer, False


player, bullets, enemies, score, spawn_timer, game_over = reset_game()

player_speed = 6
bullet_speed = 9
enemy_speed = 3.5

while True:
    clock.tick(60)  # 60 FPS

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if not game_over and event.key == pygame.K_SPACE:
                # Выстрел из центра игрока
                bullet = pygame.Rect(player.centerx - 4, player.top - 14, 8, 16)
                bullets.append(bullet)
            elif game_over and event.key == pygame.K_r:
                # Перезапуск игры на клавишу R
                player, bullets, enemies, score, spawn_timer, game_over = reset_game()

    screen.fill(BLACK)

    if not game_over:
        # Движение игрока
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed

        # Ограничение экрана
        player.x = max(0, min(WIDTH - player.width, player.x))

        # Спавн врагов
        spawn_timer += 1
        if spawn_timer >= 35:  # каждые ~0.6 сек
            spawn_timer = 0
            enemy_x = random.randint(0, WIDTH - 44)
            enemies.append(pygame.Rect(enemy_x, -44, 44, 36))

        # Движение пуль
        for bullet in bullets[:]:
            bullet.y -= bullet_speed
            if bullet.bottom < 0:
                bullets.remove(bullet)

        # Движение врагов и проверка столкновений
        for enemy in enemies[:]:
            enemy.y += enemy_speed

            # Столкновение с игроком
            if enemy.colliderect(player):
                game_over = True

            # Улетел за нижний край экрана
            if enemy.top > HEIGHT:
                enemies.remove(enemy)
                continue

            # Попадание пули во врага
            for bullet in bullets[:]:
                if enemy.colliderect(bullet):
                    bullets.remove(bullet)
                    enemies.remove(enemy)
                    score += 1
                    # Немного ускоряем врагов по мере роста счёта
                    enemy_speed = min(8.0, 3.5 + score * 0.08)
                    break

        # Отрисовка игрока (треугольник-корабль)
        ship_points = [
            (player.centerx, player.top),
            (player.left, player.bottom),
            (player.right, player.bottom),
        ]
        pygame.draw.polygon(screen, CYAN, ship_points)

        # Отрисовка пуль
        for bullet in bullets:
            pygame.draw.rect(screen, YELLOW, bullet)

        # Отрисовка врагов
        for enemy in enemies:
            pygame.draw.rect(screen, RED, enemy)

        # Отрисовка счёта
        score_text = font.render(f"Очки: {score}", True, WHITE)
        screen.blit(score_text, (15, 15))

    else:
        # Экран проигрыша
        over_text = big_font.render("GAME OVER", True, RED)
        final_score = font.render(f"Итоговый счёт: {score}", True, WHITE)
        restart_text = font.render("Нажми R для рестарта", True, YELLOW)

        screen.blit(over_text, over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))
        screen.blit(final_score, final_score.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))
        screen.blit(restart_text, restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))

    pygame.display.flip()