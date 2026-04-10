import pygame
import random

pygame.init()

WIDTH = 800
HEIGHT = 600
TILE = 30
MAX_LIVES = 3

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Hunter")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None,50)
smallfont = pygame.font.SysFont(None,35)


def can_see_player(zombie, player, walls):

    zx, zy = zombie.rect.center
    px, py = player.rect.center

    line = pygame.Rect(min(zx,px), min(zy,py), abs(px-zx)+1, abs(py-zy)+1)

    for wall in walls:
        if line.colliderect(wall):
            return False

    return True


class Player:

    def __init__(self,x,y):

        self.rect = pygame.Rect(x,y,TILE,TILE)
        self.speed = 4
        self.direction = "up"

        self.lives = 3
        self.invincible = False
        self.timer = 0

    def move(self,walls):

        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_a]:
            dx = -self.speed
            self.direction = "left"

        if keys[pygame.K_d]:
            dx = self.speed
            self.direction = "right"

        if keys[pygame.K_w]:
            dy = -self.speed
            self.direction = "up"

        if keys[pygame.K_s]:
            dy = self.speed
            self.direction = "down"

        self.rect.x += dx
        self.collide(dx,0,walls)

        self.rect.y += dy
        self.collide(0,dy,walls)

    def collide(self,dx,dy,walls):

        for wall in walls:

            if self.rect.colliderect(wall):

                if dx > 0:
                    self.rect.right = wall.left
                if dx < 0:
                    self.rect.left = wall.right
                if dy > 0:
                    self.rect.bottom = wall.top
                if dy < 0:
                    self.rect.top = wall.bottom

    def hit(self):

        if not self.invincible:

            self.lives -= 1
            self.invincible = True
            self.timer = pygame.time.get_ticks()



class Zombie:

    def __init__(self,x,y):

        self.rect = pygame.Rect(x,y,TILE,TILE)
        self.speed = 2
        self.dir = random.choice(["up","down","left","right"])
        self.patrol = 0

    def update(self,player,walls):

        if player.invincible:
            return

        px,py = player.rect.center
        zx,zy = self.rect.center

        dist = abs(px-zx)+abs(py-zy)

        see = can_see_player(self,player,walls)

        dx = 0
        dy = 0

        if dist < 230 and see:

            if px > zx: dx = self.speed
            if px < zx: dx = -self.speed
            if py > zy: dy = self.speed
            if py < zy: dy = -self.speed

        else:

            self.patrol += 1

            if self.dir == "left": dx = -self.speed
            if self.dir == "right": dx = self.speed
            if self.dir == "up": dy = -self.speed
            if self.dir == "down": dy = self.speed

            if self.patrol > 120:
                self.dir = random.choice(["up","down","left","right"])
                self.patrol = 0

        self.rect.x += dx
        self.collide(dx,0,walls)

        self.rect.y += dy
        self.collide(0,dy,walls)

    def collide(self,dx,dy,walls):

        for wall in walls:

            if self.rect.colliderect(wall):

                if dx > 0: self.rect.right = wall.left
                if dx < 0: self.rect.left = wall.right
                if dy > 0: self.rect.bottom = wall.top
                if dy < 0: self.rect.top = wall.bottom



class BossZombie(Zombie):

    def __init__(self,x,y,stage):

        super().__init__(x,y)

        self.hp = 5 + (stage//5)*2
        self.speed = 1

    def hit(self):

        self.hp -= 1

        if self.hp <= 0:
            return True

        return False



class Bullet:

    def __init__(self,x,y,dir):

        self.rect = pygame.Rect(x,y,10,10)
        self.dir = dir
        self.speed = 10

    def move(self):

        if self.dir == "up": self.rect.y -= self.speed
        if self.dir == "down": self.rect.y += self.speed
        if self.dir == "left": self.rect.x -= self.speed
        if self.dir == "right": self.rect.x += self.speed



def generate_stage(stage):

    walls = []
    zombies = []

    spawn = (80,520)

    # border
    for x in range(0,WIDTH,TILE):
        walls.append(pygame.Rect(x,0,TILE,TILE))
        walls.append(pygame.Rect(x,HEIGHT-TILE,TILE,TILE))

    for y in range(0,HEIGHT,TILE):
        walls.append(pygame.Rect(0,y,TILE,TILE))
        walls.append(pygame.Rect(WIDTH-TILE,y,TILE,TILE))

    # obstacles
    for i in range(6 + stage):

        start_x = random.randint(3,20)
        y = random.randint(3,16)
        length = random.randint(2,5)

        for j in range(length):

            rect = pygame.Rect((start_x+j)*TILE,y*TILE,TILE,TILE)

            if not rect.collidepoint(spawn):
                walls.append(rect)

    # boss spawn
    if stage % 5 == 0:

        while True:

            x = random.randint(12,18)*TILE
            y = random.randint(2,10)*TILE

            rect = pygame.Rect(x,y,TILE,TILE)

            if abs(rect.x-spawn[0]) + abs(rect.y-spawn[1]) > 300:
                zombies.append(BossZombie(x,y,stage))
                break

    # zombie spawn
    for i in range(2 + stage):

        while True:

            x = random.randint(2,22)*TILE
            y = random.randint(2,15)*TILE

            rect = pygame.Rect(x,y,TILE,TILE)

            if abs(rect.x-spawn[0]) + abs(rect.y-spawn[1]) > 250:
                zombies.append(Zombie(x,y))
                break

    return walls,zombies


# game stage

stage = 1
high_stage = 1

player = Player(80,520)
walls,zombies = generate_stage(stage)

bullets = []

stage_clear = False
game_over = False


# game loop

running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if game_over:

                if event.key == pygame.K_r:

                    stage = 1
                    player = Player(80,520)
                    walls,zombies = generate_stage(stage)
                    bullets.clear()

                    game_over = False

            elif not stage_clear:

                if event.key == pygame.K_SPACE:

                    bullets.append(Bullet(
                        player.rect.centerx,
                        player.rect.centery,
                        player.direction
                    ))

            else:

                if event.key == pygame.K_RETURN:

                    stage += 1

                    if stage > high_stage:
                        high_stage = stage

                    if stage % 5 == 0 and player.lives < MAX_LIVES:
                        player.lives += 1

                    walls,zombies = generate_stage(stage)
                    bullets.clear()

                    player.rect.topleft = (80,520)

                    stage_clear = False


    if not game_over and not stage_clear:

        player.move(walls)

        for zombie in zombies:
            zombie.update(player,walls)

        for zombie in zombies:
            if player.rect.colliderect(zombie.rect):
                player.hit()

        if player.invincible:
            if pygame.time.get_ticks() - player.timer > 2000:
                player.invincible = False


        for bullet in bullets[:]:

            bullet.move()

            if bullet.rect.x < 0 or bullet.rect.x > WIDTH:
                bullets.remove(bullet)
                continue

            remove = False

            for wall in walls:
                if bullet.rect.colliderect(wall):
                    remove = True
                    break

            for zombie in zombies[:]:

                if bullet.rect.colliderect(zombie.rect):

                    if isinstance(zombie, BossZombie):

                        dead = zombie.hit()

                        if dead:
                            zombies.remove(zombie)

                    else:
                        zombies.remove(zombie)

                    remove = True
                    break

            if remove and bullet in bullets:
                bullets.remove(bullet)


        if len(zombies) == 0:
            stage_clear = True


    if player.lives <= 0:
        game_over = True



    screen.fill((20,20,20))

    for wall in walls:
        pygame.draw.rect(screen,(120,120,120),wall)

    # player blinking
    if player.invincible:
        if pygame.time.get_ticks()%200 < 100:
            pygame.draw.rect(screen,(0,200,0),player.rect)
    else:
        pygame.draw.rect(screen,(0,200,0),player.rect)

    for zombie in zombies:

        if isinstance(zombie,BossZombie):
            pygame.draw.rect(screen,(160,0,160),zombie.rect)
        else:
            pygame.draw.rect(screen,(200,50,50),zombie.rect)

    for bullet in bullets:
        pygame.draw.rect(screen,(255,255,0),bullet.rect)

    lives_text = smallfont.render("Lives: "+str(player.lives),True,(255,255,255))
    screen.blit(lives_text,(10,10))

    stage_text = smallfont.render("Stage "+str(stage),True,(255,255,255))
    screen.blit(stage_text,(10,40))

    high_text = smallfont.render("High Stage "+str(high_stage),True,(255,255,255))
    screen.blit(high_text,(10,70))


    if stage_clear:

        text = font.render("STAGE CLEAR",True,(255,255,0))
        screen.blit(text,(WIDTH//2-150,HEIGHT//2-50))

        next_text = smallfont.render("Press ENTER for next stage",True,(255,255,255))
        screen.blit(next_text,(WIDTH//2-170,HEIGHT//2+10))


    if game_over:

        text = font.render("GAME OVER",True,(255,0,0))
        screen.blit(text,(WIDTH//2-140,HEIGHT//2-50))

        restart = smallfont.render("Press R to Restart",True,(255,255,255))
        screen.blit(restart,(WIDTH//2-130,HEIGHT//2+10))


    pygame.display.update()

pygame.quit()