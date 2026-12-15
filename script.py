
import pygame
import math
import random

pygame.init()

# ==========================================================
#                         GAME SETTINGS
# ==========================================================

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

SOLDIER_SPEED = 240

PLAYER_BULLET_SPEED = 600
ENEMY_BULLET_SPEED = 300

OBSTACLE_FILENAME = "gamegrid.txt"

GRID_START_X = 300
GRID_START_Y = 200
CELL_SIZE = 40

# ==========================================================
#                       SHIELD SETTINGS
# ==========================================================

SHIELD_RADIUS = 40
SHIELD_COLOR = (0, 180, 255)
SHIELD_ALPHA = 90

# ==========================================================
#                       LEVEL SETTINGS
# ==========================================================

LEVELS = {
    1: {
        "enemy_count": 3,
        "enemy_health": 50,
        "enemy_speed": 120,
        "shoot_delay": (2.5, 3.5),
        "enemy_damage": 5,
        "bullet_speed": 300
    },

    2: {
        "enemy_count": 5,
        "enemy_health": 75,
        "enemy_speed": 180,
        "shoot_delay": (1.5, 2.5),
        "enemy_damage": 2,
        "bullet_speed": 350
    },

    3: {
        "enemy_count": 8,
        "enemy_health": 100,
        "enemy_speed": 240,
        "shoot_delay": (0.8, 1.5),
        "enemy_damage": 2,
        "bullet_speed": 400,
        "time_limit": 120
    }
}

TOTAL_LEVELS = len(LEVELS)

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
#                         AUDIO SYSTEM
# ==========================================================

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def find_asset(filename):
    possible_paths = [
        BASE_DIR / filename,
        BASE_DIR / "assets" / filename,
        Path.cwd() / filename,
        Path.cwd() / "assets" / filename,
    ]

    for path in possible_paths:
        if path.is_file():
            return str(path)

    return None


class AudioManager:

    def __init__(self):
        self.background_started = False

        self.gun_hit = self.load_sound("gun_hit.wav", "gun_hit.mp3")
        self.shield = self.load_sound("shield.mp3")
        self.transition = self.load_sound("transition.mp3")

        self.start_background_music()

    def load_sound(self, *filenames):
        for filename in filenames:
            path = find_asset(filename)

            if path:
                try:
                    sound = pygame.mixer.Sound(path)
                    sound.set_volume(0.65)
                    return sound
                except pygame.error as error:
                    print(f"Could not load {filename}: {error}")

        print(f"Audio file not found: {' or '.join(filenames)}")
        return None

    def start_background_music(self):
        path = find_asset("background.mp3")

        if path is None:
            print("Audio file not found: background.mp3")
            return

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)  # -1 means loop forever.
            self.background_started = True
        except pygame.error as error:
            print(f"Could not start background music: {error}")

    def play_gun_hit(self):
        if self.gun_hit:
            self.gun_hit.play()

    def play_shield(self):
        if self.shield:
            self.shield.play()

    def play_transition(self):
        if self.transition:
            self.transition.play()

try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    audio = AudioManager()
except pygame.error as error:
    print(f"Audio is unavailable: {error}")
    audio = None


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

    def __init__(self, x, y):
        super().__init__()

        self.x = x
        self.y = y

        self.image = None
        self.rect = None

class OverlaySymbol(MyBoundedBaseSprite):

    def __init__(self, x, y, image):
        
        super().__init__(x, y)
        self.image = image
        self.rect = self.image.get_rect(topleft = (x, y))


class OverlayText(MyBoundedBaseSprite):

    def __init__(self, x, y, text, font, color):
        super().__init__(x, y)

        self.text = text
        self.font = font
        self.color = color

        self.image = self.font.render(
            self.text, True, self.color
        )

        self.rect = self.image.get_rect(topleft=(x, y))

    def set_text(self, new_text):
        """Change the displayed text without changing its position."""
        self.text = new_text
        old_position = self.rect.topleft
        self.image = self.font.render(self.text, True, self.color)
        self.rect = self.image.get_rect(topleft=old_position)


class OverlayCircle(MyBoundedBaseSprite):
    
    def __init__(self, x, y, radius, color):
        super().__init__(x, y)

        self.radius = radius
        self.color = color

        self.image = pygame.Surface(
            (radius * 2, radius * 2),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            self.image,
            self.color, 
            (radius, radius),
            radius
        )

        self.rect  = self.image.get_rect(topleft=(x,y))
# ==========================================================
#                       SOLDIER
# ==========================================================

class Soldier(MyBoundedBaseSprite):

    def __init__(self, x, y):

        super().__init__(x, y)

        self.original_image = pygame.image.load(
            "serene/soldier.png"
        ).convert_alpha()

        self.original_image = pygame.transform.scale(
            self.original_image,
            (50, 50)
        )

        self.original_image = pygame.transform.rotate(
            self.original_image,
            180
        )

        self.image = self.original_image

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )

        self.angle = -90

        # Shield system
        self.shield_unlocked = False
        self.shield_active = False

        # Weapon firing cooldown belongs to the player.
        self.shot_cooldown = 0.0

    # ------------------------------------------------------
    #                    WEAPON COOLDOWN
    # ------------------------------------------------------

    def update_cooldown(self, dt):
        self.shot_cooldown = max(0.0, self.shot_cooldown - dt)

    def can_shoot(self):
        return self.shot_cooldown <= 0

    def start_shoot_cooldown(self, delay):
        self.shot_cooldown = delay

    # ------------------------------------------------------
    #                       ROTATION
    # ------------------------------------------------------

    def rotate(self):

        self.image = pygame.transform.rotate(
            self.original_image,
            -self.angle
        )

        center = self.rect.center

        self.rect = self.image.get_rect(
            center=center
        )

    # ------------------------------------------------------
    #                    UNLOCK SHIELD
    # ------------------------------------------------------

    def unlock_shield(self):

        self.shield_unlocked = True
        self.shield_active = False

        print("SHIELD UNLOCKED!")

    # ------------------------------------------------------
    #                  ACTIVATE SHIELD
    # ------------------------------------------------------

    def activate_shield(self, active):

        self.shield_active = (
            active and self.shield_unlocked
        )

    # ------------------------------------------------------
    #                    DRAW SHIELD
    # ------------------------------------------------------

    def draw_shield(self, screen):

        if not self.shield_active:
            return

        shield_surface = pygame.Surface(
            (SHIELD_RADIUS * 2, SHIELD_RADIUS * 2),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            shield_surface,
            (*SHIELD_COLOR, SHIELD_ALPHA),
            (SHIELD_RADIUS, SHIELD_RADIUS),
            SHIELD_RADIUS
        )

        pygame.draw.circle(
            shield_surface,
            (100, 220, 255, 230),
            (SHIELD_RADIUS, SHIELD_RADIUS),
            SHIELD_RADIUS,
            3
        )

        screen.blit(
            shield_surface,
            (
                self.rect.centerx - SHIELD_RADIUS,
                self.rect.centery - SHIELD_RADIUS
            )
        )


# ==========================================================
#                         ENEMY
# ==========================================================

class Enemy(MyBoundedBaseSprite):

    def __init__(
        self,
        x,
        y,
        health,
        speed,
        shoot_delay
    ):

        super().__init__(x, y)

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

        # Enemy health
        self.max_health = health
        self.health = health

        # Enemy movement speed
        self.speed = speed

        self.dx = random.choice([-1, 1]) * random.uniform(
            speed * 0.7,
            speed
        )

        self.dy = random.choice([-1, 1]) * random.uniform(
            speed * 0.7,
            speed
        )

        # Enemy shooting
        self.shoot_delay = shoot_delay

        self.shoot_timer = random.uniform(
            shoot_delay[0],
            shoot_delay[1]
        )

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

        super().__init__(x, y)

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
        angle=-90,
        player=True,
        speed=None,
        damage=0,
        image_path=None,
        size=None
    ):

        super().__init__(x, y)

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

        super().__init__(0, 0)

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

        # Generate obstacles
        self.obstacle_generation()

        # Collision damage cooldown
        self.collision_timer = 0

        # Weapon selection; firing cooldown is managed by Soldier.
        self.current_weapon = 0

        # Prevent the shield activation sound from playing every frame.
        self.previous_shield_state = False

        # Level system
        self.current_level = 1
        self.level_config = LEVELS[self.current_level]

        # Timer system
        self.level_time_remaining = self.level_config.get(
            "time_limit"
        )

        # Game over reason
        self.game_over_reason = "eliminated"

        # Game states
        self.game_state = "playing"

        # Fonts
        self.game_font = pygame.font.Font(None, 60)
        self.hud_font = pygame.font.Font(None, 28)
        self.title_font = pygame.font.Font(None, 90)

        # Dedicated group for HUD overlay sprites.
        self.overlay_sprites = pygame.sprite.Group()
        self.create_hud_overlays()

        # Start first level
        self.start_level()

        # Start game
        self.main_loop()

        pygame.quit()

    # ======================================================
    #                    HUD OVERLAY SETUP
    # ======================================================

    def create_hud_overlays(self):
        """Create HUD elements using the Overlay sprite classes."""

        self.hud_text = {
            "level": OverlayText(20, 55, "", self.hud_font, (255, 220, 50)),
            "enemies": OverlayText(20, 85, "", self.hud_font, (255, 255, 255)),
            "timer": OverlayText(20, 115, "", self.hud_font, (255, 70, 70)),
            "shield": OverlayText(
                45, 143, "RIGHT CLICK: SHIELD",
                self.hud_font, (0, 200, 255)
            ),
            "weapon": OverlayText(
                35, SCREEN_HEIGHT - 75, "",
                self.hud_font, (255, 220, 50)
            ),
            "damage": OverlayText(
                35, SCREEN_HEIGHT - 45, "",
                self.hud_font, (255, 255, 255)
            ),
            "switch": OverlayText(
                SCREEN_WIDTH - 220, SCREEN_HEIGHT - 40, "",
                self.hud_font, (200, 200, 200)
            ),
        }
        self.overlay_sprites.add(*self.hud_text.values())

        # OverlaySymbol: a small heart image beside the player health bar.
        heart_image = pygame.Surface((26, 26), pygame.SRCALPHA)
        pygame.draw.circle(heart_image, (235, 55, 75), (8, 9), 7)
        pygame.draw.circle(heart_image, (235, 55, 75), (18, 9), 7)
        pygame.draw.polygon(
            heart_image, (235, 55, 75),
            [(2, 12), (24, 12), (13, 25)]
        )
        self.health_symbol = OverlaySymbol(995, 28, heart_image)
        self.overlay_sprites.add(self.health_symbol)

        # OverlayCircle: shield availability indicator.
        self.shield_circle = OverlayCircle(
            18, 140, 12, (0, 180, 255, 150)
        )
        self.shield_circle_visible = False

    def update_hud_overlays(self):
        """Refresh dynamic OverlayText objects and shield indicator."""

        weapon = WEAPONS[self.current_weapon]

        self.hud_text["level"].set_text(
            f"LEVEL: {self.current_level}/{TOTAL_LEVELS}"
        )
        self.hud_text["enemies"].set_text(
            f"Enemies: {len(self.enemies)}"
        )
        self.hud_text["weapon"].set_text(weapon["name"])
        self.hud_text["damage"].set_text(
            f"Damage: {weapon['damage']} HP"
        )
        self.hud_text["switch"].set_text("Press F to switch")

        if self.level_time_remaining is not None:
            total_seconds = max(0, math.ceil(self.level_time_remaining))
            minutes, seconds = divmod(total_seconds, 60)
            self.hud_text["timer"].set_text(
                f"TIME: {minutes:02d}:{seconds:02d}"
            )
            self.hud_text["timer"].add(self.overlay_sprites)
        else:
            self.hud_text["timer"].kill()

        if self.soldier.shield_unlocked:
            self.hud_text["shield"].add(self.overlay_sprites)
            if not self.shield_circle_visible:
                self.overlay_sprites.add(self.shield_circle)
                self.shield_circle_visible = True
        else:
            self.hud_text["shield"].kill()
            self.shield_circle.kill()
            self.shield_circle_visible = False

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
    #                     START LEVEL
    # ======================================================

    def start_level(self):

        # Get current level configuration
        self.level_config = LEVELS[self.current_level]

        # Reset timer for current level
        self.level_time_remaining = self.level_config.get(
            "time_limit"
        )

        # Reset game over reason
        self.game_over_reason = "eliminated"

        # Deactivate shield when starting a level
        self.soldier.activate_shield(False)

        # Remove previous enemies and bullets
        self.enemies.empty()
        self.bullets.empty()
        self.enemy_bullets.empty()

        # Reset cooldowns
        self.soldier.shot_cooldown = 0
        self.collision_timer = 0

        # Remove old enemy and bullet sprites
        for sprite in list(self.all_sprites):

            if isinstance(sprite, (Enemy, Bullet)):
                sprite.kill()

        # Generate enemies for this level
        self.enemy_generation()

        # Start playing
        self.game_state = "playing"

        print(f"LEVEL {self.current_level} STARTED")

    # ======================================================
    #                   ENEMY GENERATION
    # ======================================================

    def enemy_generation(self):

        enemy_count = self.level_config["enemy_count"]

        enemy_health = self.level_config["enemy_health"]

        enemy_speed = self.level_config["enemy_speed"]

        shoot_delay = self.level_config["shoot_delay"]

        for _ in range(enemy_count):

            for attempt in range(1000):

                x = random.randint(0, SCREEN_WIDTH - 50)
                y = random.randint(0, SCREEN_HEIGHT - 50)

                new_rect = pygame.Rect(x, y, 50, 50)

                # Check soldier collision
                if new_rect.colliderect(self.soldier.rect):
                    continue

                # Keep some distance from soldier
                if math.dist(
                    new_rect.center,
                    self.soldier.rect.center
                ) < 180:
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

                enemy = Enemy(
                    x,
                    y,
                    enemy_health,
                    enemy_speed,
                    shoot_delay
                )

                self.enemies.add(enemy)
                self.all_sprites.add(enemy)

                break

    # ======================================================
    #                    NEXT LEVEL
    # ======================================================

    def next_level(self):

        if audio:
            audio.play_transition()

        if self.current_level < TOTAL_LEVELS:

            self.current_level += 1

            # Unlock shield before Level 3
            if self.current_level == 3:

                self.soldier.unlock_shield()

                self.game_state = "shield_unlocked"

            else:

                self.start_level()

        else:

            self.game_state = "won"

    # ======================================================
    #                   SWITCH WEAPON
    # ======================================================

    def switch_weapon(self):

        self.current_weapon = (
            self.current_weapon + 1
        ) % len(WEAPONS)

        self.soldier.start_shoot_cooldown(0)

        weapon = WEAPONS[self.current_weapon]

        print("Selected weapon:", weapon["name"])

    # ======================================================
    #                    PLAYER SHOOTING
    # ======================================================

    def shoot(self):

        weapon = WEAPONS[self.current_weapon]

        if not self.soldier.can_shoot():
            return

        angle = self.soldier.angle

        direction = pygame.Vector2(
            math.cos(math.radians(angle)),
            math.sin(math.radians(angle))
        )

        muzzle_distance = 28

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
            angle,
            player=True,
            speed=weapon["bullet_speed"],
            damage=weapon["damage"],
            image_path=weapon["bullet_image"],
            size=weapon["bullet_size"]
        )

        self.bullets.add(bullet)
        self.all_sprites.add(bullet)

        self.soldier.start_shoot_cooldown(weapon["fire_delay"])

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

                bullet_x = (
                    enemy.rect.centerx
                    + direction.x * 25
                )

                bullet_y = (
                    enemy.rect.centery
                    + direction.y * 25
                )

                bullet = Bullet(
                    bullet_x,
                    bullet_y,
                    angle,
                    player=False,
                    speed=self.level_config["bullet_speed"],
                    damage=self.level_config["enemy_damage"]
                )

                self.enemy_bullets.add(bullet)
                self.all_sprites.add(bullet)

                enemy.shoot_timer = random.uniform(
                    enemy.shoot_delay[0],
                    enemy.shoot_delay[1]
                )

    # ======================================================
    #                    PLAYER MOVEMENT
    # ======================================================

    def move(self, keys, dt):

        dx = 0
        dy = 0

        if keys[pygame.K_a]:
            dx -= SOLDIER_SPEED * dt

        if keys[pygame.K_d]:
            dx += SOLDIER_SPEED * dt

        if keys[pygame.K_w]:
            dy -= SOLDIER_SPEED * dt

        if keys[pygame.K_s]:
            dy += SOLDIER_SPEED * dt

        movement = pygame.Vector2(dx, dy)

        # Normalize diagonal movement
        if movement.length_squared() > 0:

            if movement.length() > SOLDIER_SPEED * dt:
                movement.scale_to_length(SOLDIER_SPEED * dt)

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

                enemy.health -= bullet.damage

                bullet.kill()

                if audio:
                    audio.play_gun_hit()

                # Destroy enemy
                if enemy.health <= 0:
                    enemy.kill()

        # Check whether all enemies are eliminated
        if len(self.enemies) == 0:

            self.game_state = "level_complete"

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

                # Shield blocks enemy bullets
                if self.soldier.shield_active:

                    bullet.kill()
                    continue

                self.health_bar.decrease_health(
                    bullet.damage
                )

                bullet.kill()

                if self.health_bar.current_health <= 0:

                    self.game_state = "game_over"
                    self.game_over_reason = "eliminated"

                    return

    # ======================================================
    #                SOLDIER-ENEMY COLLISION
    # ======================================================

    def check_collision(self, dt):

        self.collision_timer -= dt

        if self.collision_timer > 0:
            return

        for enemy in self.enemies:

            if self.soldier.rect.colliderect(enemy.rect):

                # Shield blocks enemy body damage
                if self.soldier.shield_active:
                    continue

                self.health_bar.decrease_health(
                    self.level_config["enemy_damage"]
                )

                self.collision_timer = 0.7

                if self.health_bar.current_health <= 0:

                    self.game_state = "game_over"
                    self.game_over_reason = "eliminated"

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
        """Draw the dark panel behind the weapon overlay text."""
        pygame.draw.rect(
            self.screen,
            (25, 25, 25),
            (20, SCREEN_HEIGHT - 85, 250, 65),
            border_radius=8
        )

    def draw_level_hud(self):
        # Level and enemy text are drawn by overlay_sprites.
        pass

    def draw_center_message(self, title, subtitle, color):

        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill(
            (0, 0, 0, 180)
        )

        self.screen.blit(
            overlay,
            (0, 0)
        )

        # Main title
        title_text = self.title_font.render(
            title,
            True,
            color
        )

        self.screen.blit(
            title_text,
            title_text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2 - 50
                )
            )
        )

        # Subtitle
        subtitle_text = self.game_font.render(
            subtitle,
            True,
            (255, 255, 255)
        )

        self.screen.blit(
            subtitle_text,
            subtitle_text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2 + 35
                )
            )
        )

    # ======================================================
    #                  SHIELD UNLOCK SCREEN
    # ======================================================

    def draw_shield_unlock(self):

        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 210))

        self.screen.blit(
            overlay,
            (0, 0)
        )

        shield_center = (
            SCREEN_WIDTH // 2,
            210
        )

        pygame.draw.circle(
            self.screen,
            (0, 120, 180),
            shield_center,
            65
        )

        pygame.draw.circle(
            self.screen,
            (0, 200, 255),
            shield_center,
            65,
            5
        )

        shield_text = self.title_font.render(
            "S",
            True,
            (255, 255, 255)
        )

        self.screen.blit(
            shield_text,
            shield_text.get_rect(
                center=shield_center
            )
        )

        title = self.title_font.render(
            "SHIELD UNLOCKED!",
            True,
            (0, 200, 255)
        )

        self.screen.blit(
            title,
            title.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    320
                )
            )
        )

        description = self.game_font.render(
            "Your soldier now has a protective shield!",
            True,
            (255, 255, 255)
        )

        self.screen.blit(
            description,
            description.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    400
                )
            )
        )

        ability = self.hud_font.render(
            "RIGHT CLICK : ACTIVATE SHIELD",
            True,
            (0, 200, 255)
        )

        self.screen.blit(
            ability,
            ability.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    465
                )
            )
        )

        continue_text = self.game_font.render(
            "Press ENTER to start LEVEL 3",
            True,
            (255, 220, 50)
        )

        self.screen.blit(
            continue_text,
            continue_text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    540
                )
            )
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

        # Draw shield above soldier
        self.soldier.draw_shield(self.screen)

        # Enemy health bars
        self.draw_enemy_health()

        # Player health bar and overlay HUD sprites.
        self.health_bar.draw(self.screen)

        self.draw_weapon_hud()
        self.update_hud_overlays()
        self.overlay_sprites.draw(self.screen)

        # Level completed
        if self.game_state == "level_complete":

            if self.current_level < TOTAL_LEVELS:

                self.draw_center_message(
                    f"LEVEL {self.current_level} COMPLETED!",
                    "Press ENTER for next level",
                    (50, 230, 100)
                )

            else:

                self.draw_center_message(
                    "FINAL LEVEL COMPLETED!",
                    "Press ENTER to finish",
                    (50, 230, 100)
                )

        # Shield unlocked notification
        elif self.game_state == "shield_unlocked":

            self.draw_shield_unlock()

        # Victory
        elif self.game_state == "won":

            self.draw_center_message(
                "YOU WIN!",
                "All levels completed!",
                (255, 220, 50)
            )

        # Game over
        elif self.game_state == "game_over":

            if self.game_over_reason == "time_up":

                self.draw_center_message(
                    "TIME'S UP!",
                    "You failed to eliminate all enemies!",
                    (255, 70, 70)
                )

            else:

                self.draw_center_message(
                    "GAME OVER",
                    "You were eliminated!",
                    (255, 50, 50)
                )

        pygame.display.flip()

    # ======================================================
    #                       MAIN LOOP
    # ======================================================

    def main_loop(self):

        while self.run:

            dt = min(
                self.clock.tick(FPS) / 1000,
                0.05
            )

            # ==============================================
            # EVENTS
            # ==============================================

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    self.run = False

                if event.type == pygame.KEYDOWN:

                    # Weapon switching
                    if (
                        event.key == pygame.K_f
                        and self.game_state == "playing"
                    ):

                        self.switch_weapon()

                    # Next level
                    if (
                        event.key == pygame.K_RETURN
                        and self.game_state == "level_complete"
                    ):

                        self.next_level()

                    # Start Level 3 after shield unlock
                    elif (
                        event.key == pygame.K_RETURN
                        and self.game_state == "shield_unlocked"
                    ):

                        self.start_level()

                    # Finish after final level
                    elif (
                        event.key == pygame.K_RETURN
                        and self.game_state == "won"
                    ):

                        self.run = False

            # ==============================================
            # GAMEPLAY UPDATE
            # ==============================================

            if self.game_state == "playing":

                # ------------------------------------------
                # TIMER UPDATE
                # ------------------------------------------

                if self.level_time_remaining is not None:

                    self.level_time_remaining -= dt

                    if self.level_time_remaining <= 0:

                        self.level_time_remaining = 0

                        self.game_state = "game_over"

                        self.game_over_reason = "time_up"

                # Continue gameplay only if time has not expired
                if self.game_state == "playing":

                    # Update the player's weapon cooldown.
                    self.soldier.update_cooldown(dt)

                    # Player aiming
                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    dx = mouse_x - self.soldier.rect.centerx
                    dy = mouse_y - self.soldier.rect.centery

                    if dx != 0 or dy != 0:

                        self.soldier.angle = math.degrees(
                            math.atan2(dy, dx)
                        )

                    # Player movement
                    keys = pygame.key.get_pressed()

                    self.move(keys, dt)

                    # Rotate soldier
                    self.soldier.rotate()

                    # Player shooting and shield
                    mouse_buttons = pygame.mouse.get_pressed()

                    # Left click: Shoot
                    if mouse_buttons[0]:
                        self.shoot()

                    # Right click: Activate shield.
                    # Play the sound only once when the shield turns on.
                    shield_pressed = mouse_buttons[2]
                    shield_should_be_active = (
                        shield_pressed and self.soldier.shield_unlocked
                    )

                    self.soldier.activate_shield(shield_pressed)

                    if shield_should_be_active and not self.previous_shield_state:
                        if audio:
                            audio.play_shield()

                    self.previous_shield_state = shield_should_be_active

                    # Enemy movement
                    self.enemies.update(
                        self.obstacles,
                        dt
                    )

                    # Enemy shooting
                    self.enemy_shoot(dt)

                    # Bullet movement
                    self.bullets.update(dt)

                    self.enemy_bullets.update(dt)

                    # Player bullet collisions
                    self.check_bullet_collision()

                    # Continue only if the game is still playing
                    if self.game_state == "playing":

                        self.check_enemy_bullet_collision()

                    if self.game_state == "playing":

                        self.check_collision(dt)

            # ==============================================
            # RENDER
            # ==============================================

            self.render()


# ==========================================================
#                       START GAME
# ==========================================================

if __name__ == "__main__":

    game = GameLoop()