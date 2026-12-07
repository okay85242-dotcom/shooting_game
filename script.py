
import pygame
import math
import random

pygame.init()

# ==========================================================
#                         GAME SETTINGS
# ==========================================================

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

SOLDIER_SPEED = 240

PLAYER_BULLET_SPEED = 600
ENEMY_BULLET_SPEED = 300

ENEMY_COUNT = 3

OBSTACLE_FILENAME = "gamegrid.txt"

GRID_START_X = 300
GRID_START_Y = 200
CELL_SIZE = 40

ENEMY_DAMAGE = 5

# ==========================================================
#                       WEAPON SETTINGS
# ==========================================================

WEAPONS = [

    {
        "name": "PISTOL",
        "damage": 25,
        "bullet_speed": 600,
        "fire_delay": 0.35,
        "bullet_image": "serene/bullet1.png",
        "bullet_size": 20
    },

    {
        "name": "ASSAULT RIFLE",
        "damage": 10,
        "bullet_speed": 800,
        "fire_delay": 0.12,
        "bullet_image": "serene/bullet1.png",
        "bullet_size": 20
    }

]

# ==========================================================
#                         SOUND
# ==========================================================

try:
    gun_hit_sound = pygame.mixer.Sound("assets/gun_hit.wav")
except (pygame.error, FileNotFoundError):
    gun_hit_sound = None


# ==========================================================
#                    COLLISION HELPER
# ==========================================================

def move_with_obstacles(sprite, dx, dy, obstacles):

    # Horizontal movement
    sprite.rect.x += round(dx)

    for obstacle in obstacles:

        if sprite.rect.colliderect(obstacle.rect):

            if dx > 0:
                sprite.rect.right = obstacle.rect.left

            elif dx < 0:
                sprite.rect.left = obstacle.rect.right

    # Vertical movement
    sprite.rect.y += round(dy)

    for obstacle in obstacles:

        if sprite.rect.colliderect(obstacle.rect):

            if dy > 0:
                sprite.rect.bottom = obstacle.rect.top

            elif dy < 0:
                sprite.rect.top = obstacle.rect.bottom

    # Screen boundaries
    sprite.rect.clamp_ip(
        pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    )


# ==========================================================
#                  BASE SPRITE
# ==========================================================

class MyBoundedBaseSprite(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()


# ==========================================================
#                       SOLDIER
# ==========================================================

class Soldier(MyBoundedBaseSprite):

    def __init__(self, x, y):

        super().__init__()

        self.original_image = pygame.image.load(
            "serene/soldier.png"
        ).convert_alpha()

        self.original_image = pygame.transform.scale(
            self.original_image,
            (50, 50)
        )

        self.image = self.original_image

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )

        self.angle = -90

    def rotate(self):

        self.image = pygame.transform.rotate(
            self.original_image,
            -self.angle
        )

        center = self.rect.center

        self.rect = self.image.get_rect(
            center=center
        )


# ==========================================================
#                         ENEMY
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

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )

        self.max_health = 100
        self.health = 100

        self.dx = random.choice([-1, 1]) * random.randint(90, 160)
        self.dy = random.choice([-1, 1]) * random.randint(90, 160)

        self.shoot_timer = random.uniform(1.5, 3.0)

    def update(self, obstacles, dt):

        old_x = self.rect.x
        old_y = self.rect.y

        # Horizontal movement
        self.rect.x += round(self.dx * dt)

        for obstacle in obstacles:

            if self.rect.colliderect(obstacle.rect):

                self.rect.x = old_x
                self.dx *= -1
                break

        # Vertical movement
        self.rect.y += round(self.dy * dt)

        for obstacle in obstacles:

            if self.rect.colliderect(obstacle.rect):

                self.rect.y = old_y
                self.dy *= -1
                break

        # Screen boundaries
        if self.rect.left < 0:
            self.rect.left = 0
            self.dx = abs(self.dx)

        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.dx = -abs(self.dx)

        if self.rect.top < 0:
            self.rect.top = 0
            self.dy = abs(self.dy)

        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.dy = -abs(self.dy)


# ==========================================================
#                       OBSTACLES
# ==========================================================

class Obstacles(MyBoundedBaseSprite):

    def __init__(self, x, y):

        super().__init__()

        self.image = pygame.image.load(
            "serene/obstacles.png"
        ).convert_alpha()

        self.image = pygame.transform.scale(
            self.image,
            (CELL_SIZE, CELL_SIZE)
        )

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )


# ==========================================================
#                         BULLET
# ==========================================================

class Bullet(MyBoundedBaseSprite):

    def __init__(
        self,
        x,
        y,
        angle,
        player=True,
        speed=None,
        damage=0,
        image_path=None,
        size=None
    ):

        super().__init__()

        if player:

            img_path = image_path or "serene/bullet1.png"
            bullet_size = size or 20
            bullet_speed = speed or PLAYER_BULLET_SPEED

        else:

            img_path = "serene/bullet2.png"
            bullet_size = 15
            bullet_speed = speed or ENEMY_BULLET_SPEED

        self.image = pygame.image.load(
            img_path
        ).convert_alpha()

        self.image = pygame.transform.scale(
            self.image,
            (bullet_size, bullet_size)
        )

        self.rect = self.image.get_rect(
            center=(x, y)
        )

        self.damage = damage

        radians = math.radians(angle)

        self.dx = math.cos(radians) * bullet_speed
        self.dy = math.sin(radians) * bullet_speed

    def update(self, dt):

        self.rect.x += round(self.dx * dt)
        self.rect.y += round(self.dy * dt)

        # Remove bullets outside screen
        if not pygame.Rect(
            0, 0, SCREEN_WIDTH, SCREEN_HEIGHT
        ).colliderect(self.rect):

            self.kill()


# ==========================================================
#                       BACKGROUND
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
#                       HEALTH BAR
# ==========================================================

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

        if ratio > 0.5:
            color = (0, 220, 80)

        elif ratio > 0.25:
            color = (255, 200, 0)

        else:
            color = (255, 50, 50)

        pygame.draw.rect(
            screen,
            (50, 50, 50),
            (self.x, self.y, self.width, self.height),
            border_radius=8
        )

        if green_width > 0:

            pygame.draw.rect(
                screen,
                color,
                (self.x, self.y, green_width, self.height),
                border_radius=8
            )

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


# ==========================================================
#                       GAME LOOP
# ==========================================================

class GameLoop:

    def __init__(self):

        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        pygame.display.set_caption(
            "Shooter Game"
        )

        self.clock = pygame.time.Clock()

        self.run = True

        # Create soldier
        self.soldier = Soldier(500, 300)

        # Create background
        self.background = Background()

        # Create health bar
        self.health_bar = HealthBar()

        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.obstacles = pygame.sprite.Group()

        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()

        # Add soldier
        self.all_sprites.add(self.soldier)

        # Generate obstacles before enemies
        self.obstacle_generation()

        # Generate enemies
        self.enemy_generation()

        # Collision damage cooldown
        self.collision_timer = 0

        # ==============================================
        # WEAPON SYSTEM
        # ==============================================

        self.current_weapon = 0

        self.shot_cooldown = 0

        # Fonts
        self.game_font = pygame.font.Font(None, 60)
        self.hud_font = pygame.font.Font(None, 28)

        # Start game
        self.main_loop()

        pygame.quit()

    # ======================================================
    #                  OBSTACLE GENERATION
    # ======================================================

    def obstacle_generation(self):

        try:

            with open(OBSTACLE_FILENAME, "r") as file:

                for row_index, line in enumerate(file):

                    row = line.rstrip("\r\n")

                    for col_index, value in enumerate(row):

                        if value.lower() == "x":

                            x = GRID_START_X + col_index * CELL_SIZE
                            y = GRID_START_Y + row_index * CELL_SIZE

                            obstacle = Obstacles(x, y)

                            self.obstacles.add(obstacle)
                            self.all_sprites.add(obstacle)

        except FileNotFoundError:

            print("ERROR: gamegrid.txt not found!")

    # ======================================================
    #                   ENEMY GENERATION
    # ======================================================

    def enemy_generation(self):

        for _ in range(ENEMY_COUNT):

            for attempt in range(1000):

                x = random.randint(0, SCREEN_WIDTH - 50)
                y = random.randint(0, SCREEN_HEIGHT - 50)

                new_rect = pygame.Rect(x, y, 50, 50)

                # Check soldier collision
                if new_rect.colliderect(self.soldier.rect):
                    continue

                # Check obstacle collision
                if any(
                    new_rect.colliderect(o.rect)
                    for o in self.obstacles
                ):
                    continue

                # Check other enemy collision
                if any(
                    new_rect.colliderect(e.rect)
                    for e in self.enemies
                ):
                    continue

                enemy = Enemy(x, y)

                self.enemies.add(enemy)
                self.all_sprites.add(enemy)

                break

    # ======================================================
    #                   SWITCH WEAPON
    # ======================================================

    def switch_weapon(self):

        self.current_weapon = (
            self.current_weapon + 1
        ) % len(WEAPONS)

        # Reset cooldown when switching
        self.shot_cooldown = 0

        weapon = WEAPONS[self.current_weapon]

        print("Selected weapon:", weapon["name"])

    # ======================================================
    #                    PLAYER SHOOTING
    # ======================================================

    def shoot(self):

        # Get selected weapon
        weapon = WEAPONS[self.current_weapon]

        # Check cooldown
        if self.shot_cooldown > 0:
            return

        angle = self.soldier.angle

        direction = pygame.Vector2(
            math.cos(math.radians(angle)),
            math.sin(math.radians(angle))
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

        # Create bullet
        bullet = Bullet(
            bullet_x,
            bullet_y,
            angle,
            player=True,
            speed=weapon["bullet_speed"],
            damage=weapon["damage"],
            image_path=weapon["bullet_image"],
            size=weapon["bullet_size"]
        )

        self.bullets.add(bullet)
        self.all_sprites.add(bullet)

        # Apply firing delay
        self.shot_cooldown = weapon["fire_delay"]

    # ======================================================
    #                     ENEMY SHOOTING
    # ======================================================

    def enemy_shoot(self, dt):

        for enemy in self.enemies:

            enemy.shoot_timer -= dt

            if enemy.shoot_timer <= 0:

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
                    math.cos(math.radians(angle)),
                    math.sin(math.radians(angle))
                )

                bullet_x = enemy.rect.centerx + direction.x * 25
                bullet_y = enemy.rect.centery + direction.y * 25

                bullet = Bullet(
                    bullet_x,
                    bullet_y,
                    angle,
                    player=False
                )

                self.enemy_bullets.add(bullet)
                self.all_sprites.add(bullet)

                enemy.shoot_timer = random.uniform(1.5, 3.0)

    # ======================================================
    #                    PLAYER MOVEMENT
    # ======================================================

    def move(self, keys, dt):

        dx = 0
        dy = 0

        # A and D
        if keys[pygame.K_a]:
            dx -= SOLDIER_SPEED * dt

        if keys[pygame.K_d]:
            dx += SOLDIER_SPEED * dt

        # W and S
        if keys[pygame.K_w]:
            dy -= SOLDIER_SPEED * dt

        if keys[pygame.K_s]:
            dy += SOLDIER_SPEED * dt

        # Normalize diagonal movement
        movement = pygame.Vector2(dx, dy)

        if movement.length_squared() > 0:

            if movement.length() > SOLDIER_SPEED * dt:
                movement.scale_to_length(SOLDIER_SPEED * dt)

        # Move with obstacle collision
        move_with_obstacles(
            self.soldier,
            movement.x,
            movement.y,
            self.obstacles
        )

    # ======================================================
    #                 PLAYER BULLET COLLISION
    # ======================================================

    def check_bullet_collision(self):

        for bullet in list(self.bullets):

            # Obstacle collision
            if pygame.sprite.spritecollideany(
                bullet,
                self.obstacles
            ):

                bullet.kill()
                continue

            # Enemy collision
            hit_enemies = pygame.sprite.spritecollide(
                bullet,
                self.enemies,
                False
            )

            if hit_enemies:

                enemy = hit_enemies[0]

                # Apply selected weapon damage
                enemy.health -= bullet.damage

                bullet.kill()

                if gun_hit_sound:
                    gun_hit_sound.play()

                # Destroy enemy
                if enemy.health <= 0:
                    enemy.kill()

    # ======================================================
    #                 ENEMY BULLET COLLISION
    # ======================================================

    def check_enemy_bullet_collision(self):

        for bullet in list(self.enemy_bullets):

            # Obstacle collision
            if pygame.sprite.spritecollideany(
                bullet,
                self.obstacles
            ):

                bullet.kill()
                continue

            # Soldier collision
            if bullet.rect.colliderect(self.soldier.rect):

                self.health_bar.decrease_health(
                    ENEMY_DAMAGE
                )

                bullet.kill()

                if self.health_bar.current_health <= 0:
                    self.run = False

    # ======================================================
    #                SOLDIER-ENEMY COLLISION
    # ======================================================

    def check_collision(self, dt):

        self.collision_timer -= dt

        if self.collision_timer > 0:
            return

        for enemy in self.enemies:

            if self.soldier.rect.colliderect(enemy.rect):

                self.health_bar.decrease_health(10)

                self.collision_timer = 0.7

                break

    # ======================================================
    #                    ENEMY HEALTH BARS
    # ======================================================

    def draw_enemy_health(self):

        for enemy in self.enemies:

            ratio = max(
                0,
                enemy.health / enemy.max_health
            )

            bar_width = enemy.rect.width
            bar_height = 5

            bar_x = enemy.rect.left
            bar_y = enemy.rect.top - 9

            pygame.draw.rect(
                self.screen,
                (55, 25, 25),
                (bar_x, bar_y, bar_width, bar_height)
            )

            pygame.draw.rect(
                self.screen,
                (40, 220, 70),
                (
                    bar_x,
                    bar_y,
                    int(bar_width * ratio),
                    bar_height
                )
            )

    # ======================================================
    #                     WEAPON HUD
    # ======================================================

    def draw_weapon_hud(self):

        weapon = WEAPONS[self.current_weapon]

        # Weapon background
        pygame.draw.rect(
            self.screen,
            (25, 25, 25),
            (20, SCREEN_HEIGHT - 85, 250, 65),
            border_radius=8
        )

        # Weapon name
        weapon_text = self.hud_font.render(
            weapon["name"],
            True,
            (255, 220, 50)
        )

        self.screen.blit(
            weapon_text,
            (35, SCREEN_HEIGHT - 75)
        )

        # Weapon damage
        damage_text = self.hud_font.render(
            f"Damage: {weapon['damage']} HP",
            True,
            (255, 255, 255)
        )

        self.screen.blit(
            damage_text,
            (35, SCREEN_HEIGHT - 45)
        )

        # Switch instruction
        switch_text = self.hud_font.render(
            "Press F to switch",
            True,
            (200, 200, 200)
        )

        self.screen.blit(
            switch_text,
            (SCREEN_WIDTH - 220, SCREEN_HEIGHT - 40)
        )

    # ======================================================
    #                         RENDER
    # ======================================================

    def render(self):

        # Background
        self.screen.blit(
            self.background.image,
            (0, 0)
        )

        # Sprites
        self.all_sprites.draw(
            self.screen
        )

        # Enemy health
        self.draw_enemy_health()

        # Player health
        self.health_bar.draw(
            self.screen
        )

        # Enemy count
        enemy_text = self.hud_font.render(
            f"Enemies: {len(self.enemies)}",
            True,
            (255, 255, 255)
        )

        self.screen.blit(
            enemy_text,
            (20, 20)
        )

        # Weapon HUD
        self.draw_weapon_hud()

        # Game over
        if self.health_bar.current_health <= 0:

            text = self.game_font.render(
                "GAME OVER",
                True,
                (255, 50, 50)
            )

            self.screen.blit(
                text,
                text.get_rect(
                    center=(
                        SCREEN_WIDTH // 2,
                        SCREEN_HEIGHT // 2
                    )
                )
            )

        pygame.display.flip()

    # ======================================================
    #                       MAIN LOOP
    # ======================================================

    def main_loop(self):

        while self.run:

            # Delta time
            dt = min(
                self.clock.tick(FPS) / 1000,
                0.05
            )

            # ==============================================
            # UPDATE SHOOTING COOLDOWN
            # ==============================================

            self.shot_cooldown = max(
                0,
                self.shot_cooldown - dt
            )

            # ==============================================
            # EVENTS
            # ==============================================

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    self.run = False

                # Weapon switching
                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_f:

                        self.switch_weapon()

            # ==============================================
            # PLAYER AIMING
            # ==============================================

            mouse_x, mouse_y = pygame.mouse.get_pos()

            dx = mouse_x - self.soldier.rect.centerx
            dy = mouse_y - self.soldier.rect.centery

            if dx != 0 or dy != 0:

                self.soldier.angle = math.degrees(
                    math.atan2(dy, dx)
                )

            # ==============================================
            # PLAYER MOVEMENT
            # ==============================================

            keys = pygame.key.get_pressed()

            self.move(keys, dt)

            self.soldier.rotate()

            # ==============================================
            # PLAYER SHOOTING
            # ==============================================

            mouse_buttons = pygame.mouse.get_pressed()

            # Hold left mouse button to shoot continuously
            if mouse_buttons[0]:

                self.shoot()

            # ==============================================
            # ENEMY MOVEMENT
            # ==============================================

            self.enemies.update(
                self.obstacles,
                dt
            )

            # ==============================================
            # ENEMY SHOOTING
            # ==============================================

            self.enemy_shoot(dt)

            # ==============================================
            # BULLET MOVEMENT
            # ==============================================

            self.bullets.update(dt)

            self.enemy_bullets.update(dt)

            # ==============================================
            # COLLISIONS
            # ==============================================

            self.check_bullet_collision()

            self.check_enemy_bullet_collision()

            self.check_collision(dt)

            # ==============================================
            # RENDER
            # ==============================================

            self.render()

            if self.health_bar.current_health <= 0:

                pygame.time.delay(1500)

                self.run = False


# ==========================================================
#                       START GAME
# ==========================================================

if __name__ == "__main__":

    game = GameLoop()
