
import pygame
import math
import random

pygame.init()

gun_hit_sound = pygame.mixer.Sound("assets/gun_hit.wav")

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

SOLDIER_SPEED = 20
BULLET_SPEED = 10
ENEMY_COUNT = 15


# ================= SOLDIER =================

class Soldier(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.image.load('serene/soldier.png')
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.angle = 0
        self.dx = random.choice([-3, 3])
        self.dy = random.choice([-3, 3])

    def update(self):
        center = self.rect.center

        self.image = pygame.transform.rotate(
            self.scale,
            90 - self.angle
        )

        self.rect = self.image.get_rect(center=center)
        self.rect.x += self.dx
        self.rect.y += self.dy

        # Bounce from left and right walls
        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.dx = -abs(self.dx)

        if self.rect.left <= 0:
            self.rect.left = 0
            self.dx = abs(self.dx)

        # Bounce from top and bottom walls
        if self.rect.bottom >= SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.dy = -abs(self.dy)

        if self.rect.top <= 0:
            self.rect.top = 0
            self.dy = abs(self.dy)


# ================= ENEMY =================

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.image.load('serene/enemy.png')
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        # Random movement
        self.dx = random.choice([-3, -2, -1, 1, 2, 3])
        self.dy = random.choice([-3, -2, -1, 1, 2, 3])

        self.shoot_timer = random.randint(60, 180)

    def update(self):

        self.rect.x += self.dx
        self.rect.y += self.dy

        # Bounce from left and right walls
        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.dx = -abs(self.dx)

        if self.rect.left <= 0:
            self.rect.left = 0
            self.dx = abs(self.dx)

        # Bounce from top and bottom walls
        if self.rect.bottom >= SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.dy = -abs(self.dy)

        if self.rect.top <= 0:
            self.rect.top = 0
            self.dy = abs(self.dy)


# ================= ENEMY BULLET =================

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()

        self.image = pygame.image.load('serene/bullet1.png')
        self.image = pygame.transform.scale(self.image, (15, 15))

        self.rect = self.image.get_rect(center=(x, y))

        self.dx = math.cos(math.radians(angle)) * 5
        self.dy = math.sin(math.radians(angle)) * 5

    def update(self):

        self.rect.x += self.dx
        self.rect.y += self.dy

        if not pygame.display.get_surface().get_rect().colliderect(self.rect):
            self.kill()


# ================= BACKGROUND =================

class Background(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.image.load(
            "serene/Background.png"
        ).convert()

        self.image = pygame.transform.scale(
            self.image,
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )


# ================= HEALTH BAR =================

class HealthBar:
    def __init__(self):
        self.x = SCREEN_WIDTH - 250
        self.y = 30

        self.width = 220
        self.height = 22

        self.max_health = 100
        self.current_health = 100

        self.font = pygame.font.Font(None, 28)

    def draw(self, screen):

        ratio = self.current_health / self.max_health
        green_width = int(self.width * ratio)

        # Background bar
        pygame.draw.rect(
            screen,
            (50, 50, 50),
            (self.x, self.y, self.width, self.height),
            border_radius=11
        )

        # Change color depending on health
        if ratio > 0.5:
            color = (0, 220, 80)

        elif ratio > 0.25:
            color = (255, 200, 0)

        else:
            color = (255, 50, 50)

        # Green / yellow / red health
        if green_width > 0:
            pygame.draw.rect(
                screen,
                color,
                (self.x, self.y, green_width, self.height),
                border_radius=11
            )

        # Display health text
        health_text = self.font.render(
            f"HP: {self.current_health}/{self.max_health}",
            True,
            (255, 255, 255)
        )

        screen.blit(
            health_text,
            (self.x, self.y + 30)
        )

    def decrease_health(self, amount):

        self.current_health = max(
            0,
            self.current_health - amount
        )


# ================= PLAYER BULLET =================

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()

        self.image = pygame.image.load('serene/bullet1.png')
        self.image = pygame.transform.scale(self.image, (20, 20))

        self.rect = self.image.get_rect(center=(x, y))

        self.dx = math.cos(math.radians(angle)) * BULLET_SPEED
        self.dy = math.sin(math.radians(angle)) * BULLET_SPEED

    def update(self):

        self.rect.x += self.dx
        self.rect.y += self.dy

        if not pygame.display.get_surface().get_rect().colliderect(self.rect):
            self.kill()


# ================= GAME LOOP =================

class GameLoop:
    def __init__(self):

        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        pygame.display.set_caption('Shooter')

        self.clock = pygame.time.Clock()

        self.soldier = Soldier(333, 333)
        self.background = Background()

        # Initialize fixed health bar
        self.health_bar = HealthBar()

        self.enemy_bullets = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()

        self.dragging = False

        self.target_x = self.soldier.rect.centerx
        self.target_y = self.soldier.rect.centery

        # Create enemy group
        self.enemies = pygame.sprite.Group()

        # Generate random enemy positions
        for i in range(ENEMY_COUNT):

            attempts = 0

            while attempts < 1000:

                x = random.randint(0, SCREEN_WIDTH - 50)
                y = random.randint(0, SCREEN_HEIGHT - 50)

                new_rect = pygame.Rect(x, y, 50, 50)

                if not new_rect.colliderect(self.soldier.rect):

                    overlapping = False

                    for enemy in self.enemies:
                        if new_rect.colliderect(enemy.rect):
                            overlapping = True
                            break

                    if not overlapping:
                        enemy = Enemy(x, y)
                        self.enemies.add(enemy)
                        break

                attempts += 1

        # All sprites group
        self.all_sprites = pygame.sprite.Group()

        self.all_sprites.add(self.soldier)
        self.all_sprites.add(self.enemies)

        self.run = True

        self.main_loop()
        self.quit()

    # ================= ENEMY SHOOTING =================

    def enemy_shoot(self):

        for enemy in self.enemies:

            enemy.shoot_timer -= 1

            if enemy.shoot_timer <= 0:

                dx = self.soldier.rect.centerx - enemy.rect.centerx
                dy = self.soldier.rect.centery - enemy.rect.centery

                angle = math.degrees(math.atan2(dy, dx))

                direction = pygame.Vector2(
                    math.cos(math.radians(angle)),
                    math.sin(math.radians(angle))
                )

                muzzle_direction = 25

                bullet_x = (
                    enemy.rect.centerx
                    + direction.x * muzzle_direction
                )

                bullet_y = (
                    enemy.rect.centery
                    + direction.y * muzzle_direction
                )

                bullet = EnemyBullet(
                    bullet_x,
                    bullet_y,
                    angle
                )

                self.enemy_bullets.add(bullet)
                self.all_sprites.add(bullet)

                enemy.shoot_timer = random.randint(120, 240)

    # ================= PLAYER MOVEMENT =================

    def move(self, keys):

        if keys[pygame.K_LEFT]:
            self.soldier.rect.x -= SOLDIER_SPEED

        if keys[pygame.K_RIGHT]:
            self.soldier.rect.x += SOLDIER_SPEED

        if keys[pygame.K_UP]:
            self.soldier.rect.y -= SOLDIER_SPEED

        if keys[pygame.K_DOWN]:
            self.soldier.rect.y += SOLDIER_SPEED

    # ================= PLAYER SHOOTING =================

    def shoot(self):

        angle = self.soldier.angle

        # Original soldier sprite faces DOWN
        bullet_angle = angle + 270

        direction = pygame.Vector2(
            math.cos(math.radians(bullet_angle)),
            math.sin(math.radians(bullet_angle))
        )

        muzzle_distance = 25

        bullet_x = (
            self.soldier.rect.centerx
            + direction.x * muzzle_distance
        )

        bullet_y = (
            self.soldier.rect.centery
            + direction.y * muzzle_distance
        )

        bullet = Bullet(
            bullet_x,
            bullet_y,
            bullet_angle
        )

        self.bullets.add(bullet)
        self.all_sprites.add(bullet)

    # ================= COLLISION =================

    def check_collision(self):

        for enemy in self.enemies:

            if pygame.sprite.collide_rect(self.soldier, enemy):
                print("Collision detected!")

    def check_bullet_collision(self):

        for bullet in self.bullets:

            hit_enemies = pygame.sprite.spritecollide(
                bullet,
                self.enemies,
                True
            )

            if hit_enemies:
                bullet.kill()
                gun_hit_sound.play()

    # ================= ENEMY BULLET COLLISION =================

    def check_enemy_bullet_collision(self):

        for bullet in self.enemy_bullets:

            if pygame.sprite.collide_rect(bullet, self.soldier):

                print("YOU GOT HIT")

                # Decrease player health
                self.health_bar.decrease_health(10)

                # Remove bullet after hitting
                bullet.kill()

                if self.health_bar.current_health == 0:
                    print("GAME OVER")
                    self.run = False

    # ================= RENDER =================

    def render(self):

        self.screen.blit(self.background.image, (0, 0))

        self.all_sprites.draw(self.screen)

        # Draw fixed health bar on top-right
        self.health_bar.draw(self.screen)

        pygame.display.update()

    # ================= MOUSE MOVEMENT =================

    def move_soldier_mouse(self):

        if self.dragging:

            dx = self.target_x - self.soldier.rect.centerx
            dy = self.target_y - self.soldier.rect.centery

            self.soldier.rect.centerx += dx * 0.1
            self.soldier.rect.centery += dy * 0.1

    # ================= MAIN LOOP =================

    def main_loop(self):

        while self.run:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.run = False

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if event.button == 1:

                        if self.soldier.rect.collidepoint(event.pos):
                            self.dragging = True

                        else:
                            self.shoot()

                if event.type == pygame.MOUSEBUTTONUP:

                    if event.button == 1:
                        self.dragging = False

                if event.type == pygame.MOUSEMOTION:

                    self.target_x, self.target_y = event.pos

                    dx = self.target_x - self.soldier.rect.centerx
                    dy = self.target_y - self.soldier.rect.centery

                    angle = math.degrees(
                        math.atan2(dy, dx)
                    )

                    self.soldier.angle = angle

            self.move_soldier_mouse()

            # Update enemies
            self.enemies.update()
            self.enemy_shoot()

            self.check_collision()

            # Move soldier
            self.move(pygame.key.get_pressed())
            self.soldier.update()

            # Update bullets
            self.bullets.update()
            self.enemy_bullets.update()

            # Check collisions
            self.check_bullet_collision()
            self.check_enemy_bullet_collision()

            # Draw everything
            self.render()

            self.clock.tick(60)

    def quit(self):
        pygame.quit()


if __name__ == "__main__":
    game = GameLoop()
