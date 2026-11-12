import pygame
import math

from pathlib import Path
from enum import Enum

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

SOLDIER_SPEED = 20
BULLET_SPEED = 10


class Soldier(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.image.load('serene/soldier.png')
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.angle = 0

    def preprocess_images(self):
        pass

    def update(self):
        center = self.rect.center

        self.image = pygame.transform.rotate(
            self.scale,
            -self.angle
        )

        self.rect = self.image.get_rect(center=center)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.image.load('serene/enemy.png')
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)


class Background(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.image.load('serene/Background.png')
        self.scale = pygame.transform.scale(self.image, (50, 50))
        self.image = self.scale

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()

        self.image = pygame.image.load('serene/bullet1.png')
        self.image = pygame.transform.scale(self.image, (20, 20))

        self.rect = self.image.get_rect(center =(x,y))

        self.dx = math.cos(math.radians(angle)) * BULLET_SPEED
        self.dy = math.sin(math.radians(angle)) * BULLET_SPEED

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy

        if not pygame.display.get_surface().get_rect().colliderect(self.rect):
            self.kill



class GameLoop:
    def __init__(self):
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )
        pygame.display.set_caption('Shooter')

        self.clock = pygame.time.Clock()

        self.soldier = Soldier(333, 333)

        self.dragging = False
        self.target_x = self.soldier.rect.centerx
        self.target_y = self.soldier.rect.centery

        self.enemy = Enemy(233, 233)

        self.all_sprites = pygame.sprite.Group()
        self.all_sprites.add(self.soldier)
        self.all_sprites.add(self.enemy)
        self.bullets = pygame.sprite.Group()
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

    def shoot(self):
        bullet = Bullet(
            self.soldier.rect.centerx,
            self.soldier.rect.centery,
            self.soldier.angle
        )
        self.bullets.add(bullet)
        self.all_sprites.add(bullet)
        
    def check_collision(self):
        if pygame.sprite.collide_rect(
                self.soldier, self.enemy):
            print("Collision detected!")

    def check_bullet_collision(self):
        for bullet in self.bullets:
            if pygame.sprite.collide_rect(bullet, self.enemy):
                bullet.kill()
                self.enemy.kill()
                print("Enemy killed!")
    def render(self):
        self.screen.fill((0, 0, 0))
        self.all_sprites.draw(self.screen)
        pygame.display.update()

    def move_soldier_mouse(self):
        if self.dragging:
            dx = self.target_x - self.soldier.rect.centerx
            dy = self.target_y - self.soldier.rect.centery

            self.soldier.rect.centerx += dx * 0.1
            self.soldier.rect.centery += dy * 0.1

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

                    print("Event pos:", event.pos)

                    del_x = self.target_x - self.soldier.rect.centerx
                    del_y = self.target_y - self.soldier.rect.centery

                    angle = math.degrees(
                        math.atan2(del_y, del_x)
                    )

                    self.soldier.angle = angle

                    print("Angle:", angle)

            self.move_soldier_mouse()
            self.move_enemy()
            self.check_collision()

            self.move(pygame.key.get_pressed())

            self.soldier.update()
            self.bullets.update()
            self.check_bullet_collision()
            self.render()

            self.clock.tick(60)

    def quit(self):
        pygame.quit()


if __name__ == "__main__":
    game = GameLoop()