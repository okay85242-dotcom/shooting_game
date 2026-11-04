import pygame

from pathlib import Path

from enum import Enum

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

SOLDIER_SPEED = 20

BASE_PATH = Path("serene")

# magic number -> if you just use a literal number 

class Direction(Enum):
    LEFT = 1
    RIGHT = 2
    UP = 3
    DOWN = 4    


class Soldier(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load(BASE_PATH / 'soldier.png').convert_alpha()
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.dir = Direction.DOWN
        self.img_dict = {
            Direction.LEFT: pygame.image.load(BASE_PATH / 'soldier_left.png').convert_alpha(),
            Direction.RIGHT: pygame.image.load(BASE_PATH / 'soldier_right.png').convert_alpha(),
            Direction.UP: pygame.image.load(BASE_PATH / 'soldier_up.png').convert_alpha(),      
        }

    def preprocess_images(self):
        pass

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load(BASE_PATH / 'enemy.png').convert_alpha()
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class GameLoop:
    def __init__(self):
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )
        pygame.display.set_caption('Shooter')

        self.clock = pygame.time.Clock()

        self.soldier = Soldier(333, 333)
        self.enemy = Enemy(233, 233)

        self.all_sprites = pygame.sprite.Group()
        self.all_sprites.add(self.soldier)
        self.all_sprites.add(self.enemy)

        self.run = True
        self.main_loop()
        self.quit()

    def move(self, keys):
        if keys[pygame.K_LEFT]:
            self.soldier.rect.x -= SOLDIER_SPEED

        if keys[pygame.K_RIGHT]:
            self.soldier.rect.x += SOLDIER_SPEED

        if keys[pygame.K_UP]:
            self.soldier.rect.y -= SOLDIER_SPEED

        if keys[pygame.K_DOWN]:
            self.soldier.rect.y += SOLDIER_SPEED

    def move_enemy(self):
        self.enemy.rect.x += 2

        if self.enemy.rect.right > SCREEN_WIDTH:
            self.enemy.rect.right = SCREEN_WIDTH

        if self.enemy.rect.left < 0:
            self.enemy.rect.left = 0

    def check_collision(self):
        if pygame.sprite.collide_rect(self.soldier, self.enemy):
            print("Collision detected!")

    def render(self):        
        self.screen.fill((0, 0, 0))
        self.all_sprites.draw(self.screen)
        pygame.display.update()

    def main_loop(self):
        while self.run:

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.run = False

            keys = pygame.key.get_pressed()

            self.move(keys)
            self.move_enemy()
            self.check_collision()
            self.render()

            self.clock.tick(60)

    def quit(self):
        pygame.quit()


if __name__ == "__main__":
    game = GameLoop()
    print(id(game))

