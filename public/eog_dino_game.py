import pygame
import threading
import time
import socket
import json
import random
import os
import math

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ================= INIT =================
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BCI Dino Pro Max")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Segoe UI", 22)
big_font = pygame.font.SysFont("Segoe UI", 60, bold=True)

# ================= LOAD SOUNDS =================
jump_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "jump.wav"))
hit_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "hit.wav"))

# ================= LOAD BEST SCORE =================
high_score_path = os.path.join(BASE_DIR, "highscore.txt")
if os.path.exists(high_score_path):
    with open(high_score_path, "r") as f:
        high_score = int(f.read())
else:
    high_score = 0

def save_high_score(score):
    with open(high_score_path, "w") as f:
        f.write(str(score))

# ================= SOCKET =================
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(("127.0.0.1", 9000))
sock.setblocking(False)

move_left = False
move_right = False
blink = False

# ================= THREAD =================
def eye_control():
    global move_left, move_right, blink
    buffer = ""
    while True:
        try:
            buffer += sock.recv(1024).decode()
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                data = json.loads(line)
                blink = data.get("blink", 0) == 1
                direction = data.get("dir", "NEUTRAL")
                move_left = direction == "LEFT"
                move_right = direction == "RIGHT"
        except:
            pass

threading.Thread(target=eye_control, daemon=True).start()

# ================= PLAYER =================
player_w, player_h = 45, 65
player_x = WIDTH // 3
player_y = HEIGHT - 90
jumping = False
jump_vel = 13
gravity = 0.6
jump_y_vel = 0

# ================= GAME =================
score = 0
speed = 6
game_over = False
particles = []
shake = 0
intro = True

obstacles = []

# ================= INTRO SCREEN =================
def intro_screen():
    global intro
    timer = 0
    while intro:
        clock.tick(60)
        timer += 1
        win.fill((10,10,30))

        scale = 1 + 0.05 * math.sin(timer * 0.1)
        title = big_font.render("BCI DINO", True, (0,255,200))
        rect = title.get_rect(center=(WIDTH//2, HEIGHT//2-50))
        win.blit(title, rect)

        sub = font.render("Blink to Start", True, (255,255,255))
        win.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2+20))

        pygame.display.update()

        if blink:
            intro = False

# ================= RESET =================
def reset_game():
    global score, speed, game_over, obstacles, player_y, jumping
    score = 0
    speed = 6
    obstacles.clear()
    player_y = HEIGHT - 90
    jumping = False
    game_over = False

# ================= SKY =================
def draw_sky():
    if score < 1000:
        top = (135, 206, 250)
        bottom = (255,255,255)
    elif score < 2500:
        top = (255,140,0)
        bottom = (75,0,130)
    else:
        top = (10,10,40)
        bottom = (0,255,200)

    for y in range(HEIGHT):
        ratio = y/HEIGHT
        r = int(top[0]*(1-ratio)+bottom[0]*ratio)
        g = int(top[1]*(1-ratio)+bottom[1]*ratio)
        b = int(top[2]*(1-ratio)+bottom[2]*ratio)
        pygame.draw.line(win,(r,g,b),(0,y),(WIDTH,y))

# ================= PARTICLES =================
def create_particles(x,y):
    for _ in range(15):
        particles.append([x,y,random.randint(-4,4),random.randint(-4,-1),random.randint(3,6)])

def update_particles():
    for p in particles:
        p[0]+=p[2]
        p[1]+=p[3]
        p[4]-=0.2
    particles[:] = [p for p in particles if p[4]>0]

def draw_particles():
    for p in particles:
        pygame.draw.circle(win,(0,255,200),(int(p[0]),int(p[1])),int(p[4]))

# ================= MAIN =================
intro_screen()

running = True
while running:
    clock.tick(60)

    if shake > 0:
        offset_x = random.randint(-5,5)
        offset_y = random.randint(-5,5)
        shake -= 1
    else:
        offset_x = 0
        offset_y = 0

    win.fill((0,0,0))
    draw_sky()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not game_over:
        speed = 6 + score//300

        if move_left:
            player_x -= 4
        if move_right:
            player_x += 4
        player_x = max(0,min(WIDTH-player_w,player_x))

        if blink and not jumping:
            jumping = True
            jump_y_vel = -jump_vel
            jump_sound.play()
            create_particles(player_x+20,player_y+60)

        if jumping:
            player_y += jump_y_vel
            jump_y_vel += gravity
            if player_y >= HEIGHT-90:
                player_y = HEIGHT-90
                jumping = False

        if random.randint(1,60)==1:
            obstacles.append(pygame.Rect(WIDTH,HEIGHT-60,25,40))

        for o in obstacles:
            o.x -= speed

        obstacles[:] = [o for o in obstacles if o.x>-30]

        for o in obstacles:
            if pygame.Rect(player_x,player_y,player_w,player_h).colliderect(o):
                game_over = True
                hit_sound.play()
                shake = 20
                if score>high_score:
                    high_score = score
                    save_high_score(high_score)

        score +=1

    else:
        overlay = pygame.Surface((WIDTH,HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((10,10,20))
        win.blit(overlay,(0,0))

        text = big_font.render("GAME OVER",True,(255,80,80))
        win.blit(text,(WIDTH//2-text.get_width()//2,HEIGHT//2-50))

        info = font.render(f"Score: {score}  Best: {high_score}",True,(255,255,255))
        win.blit(info,(WIDTH//2-info.get_width()//2,HEIGHT//2+20))

        restart = font.render("Blink to Restart",True,(0,255,200))
        win.blit(restart,(WIDTH//2-restart.get_width()//2,HEIGHT//2+60))

        if blink:
            reset_game()

    update_particles()

    # DRAW PLAYER
    pygame.draw.rect(win,(0,255,200),(player_x+offset_x,player_y+offset_y,player_w,player_h),border_radius=10)

    for o in obstacles:
        pygame.draw.rect(win,(0,200,100),(o.x+offset_x,o.y+offset_y,o.w,o.h),border_radius=5)

    draw_particles()

    ui = font.render(f"SCORE: {score}   BEST: {high_score}",True,(255,255,255))
    win.blit(ui,(20,20))

    pygame.display.update()

pygame.quit()
sock.close() 