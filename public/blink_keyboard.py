import pygame
import threading
import time
import socket
import json

# ================= SOCKET SETUP =================
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(("127.0.0.1", 9000))
sock.setblocking(False)

blink = False
move_left = False
move_right = False
blink_locked = False

# ================= BLINK THREAD =================
def eye_control():
    global blink, move_left, move_right
    buffer = ""

    while True:
        try:
            data = sock.recv(1024).decode()
            buffer += data

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                packet = json.loads(line)

                blink = packet.get("blink", 0) == 1
                move_left = packet.get("dir") == "LEFT"
                move_right = packet.get("dir") == "RIGHT"
        except:
            pass

threading.Thread(target=eye_control, daemon=True).start()

# ================= PYGAME =================
pygame.init()
WIDTH, HEIGHT = 1100, 650
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🧠 Blink Keyboard - Advanced UI")

font = pygame.font.SysFont("Segoe UI", 30, bold=True)
big_font = pygame.font.SysFont("Segoe UI", 45, bold=True)
small_font = pygame.font.SysFont("Segoe UI", 20)

clock = pygame.time.Clock()

# ================= COLORS =================
BG = (10, 10, 25)
KEY = (40, 40, 70)
HOVER = (0, 200, 255)
GLOW = (0, 255, 180)
TEXT = (255, 255, 255)

# ================= KEYBOARD =================
keys = [
    ["1","2","3","4","5","6","7","8","9","0"],   # 🔢 Numbers row
    ["A","B","C","D","E","F","G"],
    ["H","I","J","K","L","M","N"],
    ["O","P","Q","R","S","T","U"],
    ["V","W","X","Y","Z","_","<","OK"]
]

rows = len(keys)

row = 0
col = 0
direction = 1

typed_text = ""

SLIDE_DELAY = 0.7
last_move = time.time()

# ================= DRAW FUNCTION =================
def draw():
    win.fill(BG)

    # ---------- TITLE ----------
    title = big_font.render("Blink Controlled Keyboard", True, GLOW)
    win.blit(title, (WIDTH//2 - title.get_width()//2, 10))

    # ---------- TEXT BOX ----------
    box = pygame.Rect(50, 70, WIDTH - 100, 80)
    pygame.draw.rect(win, (20, 20, 40), box, border_radius=15)
    pygame.draw.rect(win, GLOW, box, 2, border_radius=15)

    text_surface = big_font.render(typed_text, True, TEXT)
    win.blit(text_surface, (box.x + 10, box.y + 20))

    # ---------- STATUS ----------
    status = small_font.render("Blink to select | Auto scanning active", True, (180,180,180))
    win.blit(status, (50, 160))

    # ---------- KEYBOARD ----------
    start_x = 60
    start_y = 200
    key_w = 90
    key_h = 70

    for r in range(rows):
        for c in range(len(keys[r])):
            x = start_x + c * (key_w + 12)
            y = start_y + r * (key_h + 12)

            rect = pygame.Rect(x, y, key_w, key_h)

            # Shadow
            shadow = rect.copy()
            shadow.y += 6
            pygame.draw.rect(win, (0,0,0), shadow, border_radius=12)

            # Selected key
            if r == row and c == col:
                pygame.draw.rect(win, HOVER, rect, border_radius=12)
                pygame.draw.rect(win, GLOW, rect, 3, border_radius=12)
            else:
                pygame.draw.rect(win, KEY, rect, border_radius=12)

            # Label
            label = font.render(keys[r][c], True, TEXT)
            win.blit(label, (
                x + key_w//2 - label.get_width()//2,
                y + key_h//2 - label.get_height()//2
            ))

    pygame.display.update()

# ================= MAIN LOOP =================
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # ---------- AUTO SLIDE ----------
    if time.time() - last_move > SLIDE_DELAY:
        last_move = time.time()

        col += direction

        if col >= len(keys[row]) or col < 0:
            col -= direction
            row += direction

            if row >= rows or row < 0:
                direction *= -1
                row += direction

            col = 0 if direction == 1 else len(keys[row]) - 1

    # ---------- BLINK SELECT ----------
    if blink and not blink_locked:
        blink_locked = True

        key = keys[row][col]
        print("Selected:", key)

        if key == "_":
            typed_text += " "
        elif key == "<":
            typed_text = typed_text[:-1]
        elif key == "OK":
            print("FINAL TEXT:", typed_text)
        else:
            typed_text += key

    if not blink:
        blink_locked = False

    draw()

pygame.quit()
sock.close()