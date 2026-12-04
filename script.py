import pygame
import math
import random

pygame.init()

gun_hit_sound = pygame.mixer.Sound("assets/gun_hit.wav")

# ================= GAME SETTINGS =================

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

SOLDIER_SPEED = 20
BULLET_SPEED = 10

ENEMY_COUNT = 1
OBSTACLE_COUNT = 10

OBSTACLE_FILENAME = "gamegrid.txt"

GRID_ROWS = 5
GRID_COLS = 5

GRID_START_X = 300
GRID_START_Y = 200

CELL_SIZE = 40



# ==========================================================
# ================= BOUNDED BASE SPRITE ===================
# ==========================================================

class MyBoundedBaseSprite(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

    def update_bbox(self):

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


# ==========================================================
# ======================= SOLDIER ==========================
# ==========================================================

class Soldier(MyBoundedBaseSprite):

    def __init__(self, x, y):
        super().__init__()

        self.x = x
        self.y = y

        # Load original image
        self.original_image = pygame.image.load(
            "serene/soldier.png"
        ).convert_alpha()

        self.original_image = pygame.transform.scale(
            self.original_image,
            (50, 50)
        )

        # Current image
        self.image = self.original_image

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.position = pygame.Vector2(x, y)

        # Initial angle
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        direction = mouse_pos - self.position

        if direction.length() > 0:
            self.angle = pygame.Vector2(1, 0).angle_to(direction)
        else:
            self.angle = -90

    def rotate(self):

        # Rotate the ORIGINAL image.
        # Do not rotate an already rotated image.
        self.image = pygame.transform.rotate(
            self.original_image,
            -self.angle
        )

        # Keep the soldier's center in the same position
        center = self.rect.center
        self.rect = self.image.get_rect(center=center)


# ==========================================================
# ======================== ENEMY ===========================
# ==========================================================

class Enemy(MyBoundedBaseSprite):

    def __init__(self, x, y):
        super().__init__()

        self.original_image = pygame.image.load(
            "serene/enemy.png"
        ).convert_alpha()

        self.original_image = pygame.transform.scale(
            self.original_image,
            (50, 50)
        )

        self.image = self.original_image

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        # Random movement
        self.dx = random.choice([
            -3, -2, -1, 1, 2, 3
        ])

        self.dy = random.choice([
            -3, -2, -1, 1, 2, 3
        ])

        # Shooting timer
        self.shoot_timer = random.randint(60, 180)

    def update(self):

        # Move enemy
        self.rect.x += self.dx
        self.rect.y += self.dy

        # Bounce from screen boundaries
        self.update_bbox()


# ==========================================================
# ======================= OBSTACLES ========================
# ==========================================================

class Obstacles(MyBoundedBaseSprite):

    def __init__(self, x, y,):
        super().__init__()

        self.image = pygame.image.load(
            "serene/obstacles.png"
        ).convert_alpha()

        self.image = pygame.transform.scale(
            self.image,
            (CELL_SIZE, CELL_SIZE)
        )

        # x and y are the top-left corner of this grid cell
        self.rect = self.image.get_rect(
            topleft=(x, y)
        )


class Bullet(MyBoundedBaseSprite):

    def __init__(self, x, y, angle, player=True):
        super().__init__()

        # Select image according to who fired the bullet
        img_path = {
            True: "serene/bullet1.png",
            False: "serene/bullet2.png"
        }[player]

        self.image = pygame.image.load(
            img_path
        ).convert_alpha()

        # Different sizes for player and enemy bullets
        bullet_size = 20 if player else 15

        self.image = pygame.transform.scale(
            self.image,
            (bullet_size, bullet_size)
        )

        self.rect = self.image.get_rect(
            center=(x, y)
        )

        # Different speeds
        bullet_speed = BULLET_SPEED if player else 5

        self.dx = (
            math.cos(math.radians(angle))
            * bullet_speed
        )

        self.dy = (
            math.sin(math.radians(angle))
            * bullet_speed
        )

    def update(self):

        self.rect.x += self.dx
        self.rect.y += self.dy

        # Remove bullet when it leaves screen
        if not pygame.display.get_surface().get_rect().colliderect(
            self.rect
        ):
            self.kill()
# ==========================================================
# ======================= BACKGROUND =======================
# ==========================================================

class Background(MyBoundedBaseSprite):

    def __init__(self):
        super().__init__()

        self.image = pygame.image.load(
            "serene/Background.png"
        ).convert()

        self.image = pygame.transform.scale(
            self.image,
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.rect = self.image.get_rect(
            topleft=(0, 0)
        )


# ==========================================================
# ======================= HEALTH BAR =======================
# ==========================================================

class HealthBar(MyBoundedBaseSprite):

    def __init__(self):
        super().__init__()

        self.x = SCREEN_WIDTH - 250
        self.y = 30

        self.width = 220
        self.height = 22

        self.max_health = 100
        self.current_health = 100

        self.font = pygame.font.Font(
            None,
            28
        )

    def draw(self, screen):

        ratio = self.current_health / self.max_health

        green_width = int(
            self.width * ratio
        )

        # Background bar
        pygame.draw.rect(
            screen,
            (50, 50, 50),
            (
                self.x,
                self.y,
                self.width,
                self.height
            ),
            border_radius=11
        )

        # Change color depending on health
        if ratio > 0.5:
            color = (0, 220, 80)

        elif ratio > 0.25:
            color = (255, 200, 0)

        else:
            color = (255, 50, 50)

        # Health amount
        if green_width > 0:
            pygame.draw.rect(
                screen,
                color,
                (
                    self.x,
                    self.y,
                    green_width,
                    self.height
                ),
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
            (
                self.x,
                self.y + 30
            )
        )

    def decrease_health(self, amount):

        self.current_health = max(
            0,
            self.current_health - amount
        )

# ==========================================================
# ======================== GAME LOOP ========================
# ==========================================================

class GameLoop:

    def __init__(self):

        self.screen = pygame.display.set_mode(
            (
                SCREEN_WIDTH,
                SCREEN_HEIGHT
            )
        )

        pygame.display.set_caption(
            "Shooter"
        )

        self.clock = pygame.time.Clock()

        # FIXED:
        # Soldier was previously at y = 1000,
        # which is outside a 600-pixel-high screen.
        self.soldier = Soldier(500, 300)

        self.background = Background()

        # Fixed health bar
        self.health_bar = HealthBar()

        # Bullet groups
        self.enemy_bullets = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()

        # Enemy and obstacle groups
        self.enemies = pygame.sprite.Group()
        self.obstacles = pygame.sprite.Group()

        # All visible sprites
        self.all_sprites = pygame.sprite.Group()

        self.all_sprites.add(
            self.soldier
        )

        self.dragging = False

        self.target_x = self.soldier.rect.centerx
        self.target_y = self.soldier.rect.centery

        # FIXED:
        # Generate these only once.
        self.enemy_generation()
        self.obstacle_generation()

        self.run = True

        self.main_loop()

        self.quit()

    # ======================================================
    # ================= OBSTACLE CREATION =================
    # ======================================================

    def obstacle(self, x, y):

        obstacle = Obstacles(x, y)

        # Add obstacle to its group
        self.obstacles.add(obstacle)

        # Add obstacle to visible sprites
        self.all_sprites.add(obstacle)

    # ======================================================
    # ================ OBSTACLE GENERATION ================
    # ======================================================

    def obstacle_generation(self):

        # Read the grid one row at a time.
        # Keep spaces because they determine each column position.
        with open(OBSTACLE_FILENAME, "r") as file:

            for row_index, line in enumerate(file):

                # Remove only the newline characters, not spaces.
                row = line.rstrip("\r\n")

                for col_index, value in enumerate(row):

                    # An "x" in the file represents an obstacle.
                    if value.lower() == "x":

                        x = GRID_START_X + col_index * CELL_SIZE
                        y = GRID_START_Y + row_index * CELL_SIZE

                        # Create an obstacle sprite and add it to both groups.
                        self.obstacle(x, y)
    # ======================================================
    # ================= ENEMY GENERATION ==================
    # ======================================================

    def enemy_generation(self):

        # Generate random enemy positions

        for i in range(ENEMY_COUNT):

            attempts = 0

            while attempts < 1000:

                x = random.randint(
                    0,
                    SCREEN_WIDTH - 50
                )

                y = random.randint(
                    0,
                    SCREEN_HEIGHT - 50
                )

                new_rect = pygame.Rect(
                    x,
                    y,
                    50,
                    50
                )

                # Do not spawn on soldier
                if not new_rect.colliderect(
                    self.soldier.rect
                ):

                    overlapping = False

                    # Check other enemies
                    for enemy in self.enemies:

                        if new_rect.colliderect(
                            enemy.rect
                        ):
                            overlapping = True
                            break

                    if not overlapping:

                        enemy = Enemy(
                            x,
                            y
                        )

                        self.enemies.add(
                            enemy
                        )

                        self.all_sprites.add(
                            enemy
                        )

                        break

                attempts += 1

    # ======================================================
    # ================= BULLET GENERATION =================
    # ======================================================

    def shooting(
        self,
        bullet_x,
        bullet_y,
        angle
    ):

        bullet = Bullet(
            bullet_x,
            bullet_y,
            angle
        )

        return bullet

    # ======================================================
    # ================= ENEMY SHOOTING =====================
    # ======================================================

    def enemy_shoot(self):

        for enemy in self.enemies:

            enemy.shoot_timer -= 1

            if enemy.shoot_timer <= 0:

                # Direction from enemy to soldier
                dx = (
                    self.soldier.rect.centerx
                    - enemy.rect.centerx
                )

                dy = (
                    self.soldier.rect.centery
                    - enemy.rect.centery
                )

                angle = math.degrees(
                    math.atan2(dy, dx)
                )

                direction = pygame.Vector2(
                    math.cos(
                        math.radians(angle)
                    ),
                    math.sin(
                        math.radians(angle)
                    )
                )

                # Distance from enemy center
                muzzle_direction = 25

                bullet_x = (
                    enemy.rect.centerx
                    + direction.x
                    * muzzle_direction
                )

                bullet_y = (
                    enemy.rect.centery
                    + direction.y
                    * muzzle_direction
                )

                bullet = Bullet(
                    bullet_x,
                    bullet_y,
                    angle
                )

                self.enemy_bullets.add(
                    bullet
                )

                self.all_sprites.add(
                    bullet
                )

                # Reset shooting timer
                enemy.shoot_timer = random.randint(
                    120,
                    240
                )

    # ======================================================
    # ================= PLAYER MOVEMENT ===================
    # ======================================================

    def move(self, keys):

        def move(self, keys):

            # Move horizontally
            if keys[pygame.K_a]:
                self.soldier.rect.x -= SOLDIER_SPEED

            if keys[pygame.K_d]:
                self.soldier.rect.x += SOLDIER_SPEED

            # Check horizontal collision
            for obstacle in self.obstacles:

                if self.soldier.rect.colliderect(obstacle.rect):

                    if keys[pygame.K_a]:
                        self.soldier.rect.left = obstacle.rect.right

                    if keys[pygame.K_d]:
                        self.soldier.rect.right = obstacle.rect.left

            # Move vertically
            if keys[pygame.K_w]:
                self.soldier.rect.y -= SOLDIER_SPEED

            if keys[pygame.K_s]:
                self.soldier.rect.y += SOLDIER_SPEED

            # Check vertical collision
            for obstacle in self.obstacles:

                if self.soldier.rect.colliderect(obstacle.rect):

                    if keys[pygame.K_w]:
                        self.soldier.rect.top = obstacle.rect.bottom

                    if keys[pygame.K_s]:
                        self.soldier.rect.bottom = obstacle.rect.top

            # Keep soldier inside screen
            self.soldier.rect.clamp_ip(
                self.screen.get_rect()
            )
    # ======================================================
    # ================= PLAYER SHOOTING ===================
    # ======================================================

    def shoot(self):

        angle = self.soldier.angle

        # Original soldier sprite faces DOWN.
        #
        # Therefore the bullet direction needs
        # an additional 270-degree adjustment.
        bullet_angle = angle

        direction = pygame.Vector2(
            math.cos(
                math.radians(bullet_angle)
            ),
            math.sin(
                math.radians(bullet_angle)
            )
        )

        # Distance from soldier center
        muzzle_distance = 25

        bullet_x = (
            self.soldier.rect.centerx
            + direction.x
            * muzzle_distance
        )

        bullet_y = (
            self.soldier.rect.centery
            + direction.y
            * muzzle_distance
        )

        # bullet_x = self.soldier.rect.centerx
        # bullet_y = self.soldier.rect.centery

        bullet = self.shooting(
            bullet_x,
            bullet_y,
            bullet_angle
        )

        self.bullets.add(
            bullet
        )

        self.all_sprites.add(
            bullet
        )

    # ======================================================
    # ====================== COLLISION ====================
    # ======================================================

    def check_collision(self):

        for enemy in self.enemies:

            if pygame.sprite.collide_rect(
                self.soldier,
                enemy
            ):

                print(
                    "Collision detected!"
                )

    # ======================================================
    # ================ PLAYER BULLET COLLISION =============
    # ======================================================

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

    # ======================================================
    # =============== ENEMY BULLET COLLISION ===============
    # ======================================================

    def check_enemy_bullet_collision(self):

        for bullet in self.enemy_bullets:

            if pygame.sprite.collide_rect(
                bullet,
                self.soldier
            ):
            

                print(
                    "YOU GOT HIT"
                )

                # Decrease player health
                self.health_bar.decrease_health(
                    5
                )

                # Remove bullet
                bullet.kill()

                # Game over
                if self.health_bar.current_health == 0:

                    print(
                        "GAME OVER"
                    )

                    self.run = False

    # ======================================================
    # ======================== RENDER ======================
    # ======================================================

    def render(self):

        # Background
        self.screen.blit(
            self.background.image,
            (0, 0)
        )

        # All sprites
        self.all_sprites.draw(
            self.screen
        )

        # Fixed health bar
        self.health_bar.draw(
            self.screen
        )


        pygame.display.update()

    # ======================================================
    # ====================== MAIN LOOP =====================
    # ======================================================

    def main_loop(self):

        while self.run:

            # ==================================================
            # ===================== EVENTS =====================
            # ==================================================

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    self.run = False

                # ================= MOUSE DOWN =================

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if event.button == 1:

                        # Click on soldier = start dragging
                        if self.soldier.rect.collidepoint(
                            event.pos
                        ):

                            self.dragging = True

                        # Click elsewhere = shoot
                        else:

                            self.shoot()

                # ================= MOUSE UP ===================

                if event.type == pygame.MOUSEBUTTONUP:

                    if event.button == 1:

                        self.dragging = False

                # ================= MOUSE MOTION ===============

                if event.type == pygame.MOUSEMOTION:

                    self.target_x, self.target_y = event.pos

                    dx = (
                        self.target_x
                        - self.soldier.rect.centerx
                    )

                    dy = (
                        self.target_y
                        - self.soldier.rect.centery
                    )

                    angle = math.degrees(
                        math.atan2(
                            dy,
                            dx
                        )
                    )

                    self.soldier.angle = angle

            # ==================================================
            # ====================== UPDATE ====================
            # ==================================================

            # Update enemies
            self.enemies.update()

            # Enemy shooting
            self.enemy_shoot()

            # Player movement
            self.move(
                pygame.key.get_pressed()
            )

            # Rotate soldier toward mouse
            self.soldier.rotate()

            # Update player bullets
            self.bullets.update()

            # Update enemy bullets
            self.enemy_bullets.update()

            # ==================================================
            # ==================== COLLISIONS ==================
            # ==================================================

            self.check_collision()

            self.check_bullet_collision()

            self.check_enemy_bullet_collision()

            # ==================================================
            # ====================== RENDER ====================
            # ==================================================

            self.render()

            # 60 FPS
            self.clock.tick(60)

    # ======================================================
    # ========================= QUIT =======================
    # ======================================================

    def quit(self):

        pygame.quit()


# ==========================================================
# ======================= START GAME =======================
# ==========================================================

if __name__ == "__main__":

    game = GameLoop()