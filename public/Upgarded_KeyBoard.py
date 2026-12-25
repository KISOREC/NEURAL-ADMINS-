import pygame
import threading
import time
import socket
import json

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(("127.0.0.1", 9000))
sock.setblocking(False)

blink = False
eye_state = "NEUTRAL"

def eye_control():
    global blink, eye_state

    buffer = ""

    while True:
        try:
            data = sock.recv(1024)

            if not data:
                continue

            buffer += data.decode(errors="ignore")

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)

                if not line.strip():
                    continue

                data = json.loads(line)

                blink = data.get("blink", 0) == 1

                direction = data.get("dir", "NEUTRAL")

                if direction == "LEFT":
                    eye_state = "LEFT"

                elif direction == "RIGHT":
                    eye_state = "RIGHT"

                else:
                    eye_state = "NEUTRAL"

        except BlockingIOError:
            pass

        except Exception:
            pass

threading.Thread(target=eye_control, daemon=True).start()

pygame.init()

WIDTH, HEIGHT = 1100, 650

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Blink Controlled Keyboard")

font = pygame.font.SysFont("Segoe UI", 30, bold=True)
big_font = pygame.font.SysFont("Segoe UI", 45, bold=True)
small_font = pygame.font.SysFont("Segoe UI", 20)

clock = pygame.time.Clock()

BG = (10, 10, 25)
KEY = (40, 40, 70)
HOVER = (0, 200, 255)
GLOW = (0, 255, 180)
TEXT = (255, 255, 255)

keys = [
    ["1","2","3","4","5","6","7","8","9","0"],
    ["A","B","C","D","E","F","G"],
    ["H","I","J","K","L","M","N"],
    ["O","P","Q","R","S","T","U"],
    ["V","W","X","Y","Z","_","<","OK"]
]

rows = len(keys)

row = 0
col = 0
typed_text = ""

last_eye_action = "NEUTRAL"

def draw():
    win.fill(BG)

    title = big_font.render(
        "Blink Controlled Keyboard",
        True,
        GLOW
    )

    win.blit(
        title,
        (
            WIDTH // 2 - title.get_width() // 2,
            10
        )
    )

    box = pygame.Rect(
        50,
        70,
        WIDTH - 100,
        80
    )

    pygame.draw.rect(
        win,
        (20, 20, 40),
        box,
        border_radius=15
    )

    pygame.draw.rect(
        win,
        GLOW,
        box,
        2,
        border_radius=15
    )

    text_surface = big_font.render(
        typed_text,
        True,
        TEXT
    )

    win.blit(
        text_surface,
        (
            box.x + 10,
            box.y + 20
        )
    )

    status = small_font.render(
        "Move eyes LEFT / RIGHT | Blink to select",
        True,
        (180, 180, 180)
    )

    win.blit(
        status,
        (50, 160)
    )

    start_x = 60
    start_y = 200

    key_w = 90
    key_h = 70

    for r in range(rows):
        for c in range(len(keys[r])):
            x = start_x + c * (key_w + 12)
            y = start_y + r * (key_h + 12)

            rect = pygame.Rect(
                x,
                y,
                key_w,
                key_h
            )

            shadow = rect.copy()
            shadow.y += 6

            pygame.draw.rect(
                win,
                (0, 0, 0),
                shadow,
                border_radius=12
            )

            if r == row and c == col:
                pygame.draw.rect(
                    win,
                    HOVER,
                    rect,
                    border_radius=12
                )

                pygame.draw.rect(
                    win,
                    GLOW,
                    rect,
                    3,
                    border_radius=12
                )

            else:
                pygame.draw.rect(
                    win,
                    KEY,
                    rect,
                    border_radius=12
                )

            label = font.render(
                keys[r][c],
                True,
                TEXT
            )

            win.blit(
                label,
                (
                    x + key_w // 2 - label.get_width() // 2,
                    y + key_h // 2 - label.get_height() // 2
                )
            )

    pygame.display.update()

running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if eye_state != last_eye_action:
        if eye_state == "RIGHT":
            col += 1
            if col >= len(keys[row]):
                col = 0
                row = (row + 1) % rows

        elif eye_state == "LEFT":
            col -= 1
            if col < 0:
                row = (row - 1) % rows
                col = len(keys[row]) - 1

        last_eye_action = eye_state

    if blink:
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

        blink = False

    draw()

pygame.quit()
sock.close()
