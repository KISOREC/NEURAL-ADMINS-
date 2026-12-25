import pygame
import threading
import serial
import time

# ================= SERIAL =================
ser = serial.Serial('COM6', 9600)   # CHANGE PORT
time.sleep(2)

# ================= PARAMETERS =================
CALIBRATION_TIME = 3

LEFT_THRESHOLD = -20
RIGHT_THRESHOLD = 20
NEUTRAL_ZONE = 8

BLINK_DELTA = 60
MIN_BLINK_INTERVAL = 0.5

baseline = 0
readings = []

prev_signal = 0
last_blink_time = 0
blink = False

eye_state = "NEUTRAL"

# ================= EYE CONTROL THREAD =================
def eye_control():
    global baseline, prev_signal, last_blink_time
    global blink, eye_state

    print("Calibrating... Look straight")

    start = time.time()
    while time.time() - start < CALIBRATION_TIME:
        line = ser.readline().decode(errors='ignore').strip()
        if line.isdigit():
            readings.append(int(line))

    baseline = sum(readings) / len(readings)
    print("Baseline:", baseline)

    while True:
        try:
            line = ser.readline().decode(errors='ignore').strip()
            if not line.isdigit():
                continue

            signal = int(line)
            diff = signal - baseline
            now = time.time()

            # -------- BLINK --------
            delta = abs(signal - prev_signal)
            if delta > BLINK_DELTA and (now - last_blink_time) > MIN_BLINK_INTERVAL:
                blink = True
                last_blink_time = now

            prev_signal = signal

            # -------- LEFT / RIGHT --------
            if diff < LEFT_THRESHOLD:
                eye_state = "LEFT"
            elif diff > RIGHT_THRESHOLD:
                eye_state = "RIGHT"
            elif abs(diff) < NEUTRAL_ZONE:
                eye_state = "NEUTRAL"

        except:
            pass


threading.Thread(target=eye_control, daemon=True).start()

# ================= PYGAME =================
pygame.init()
WIDTH, HEIGHT = 1100, 650
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Blink Controlled Keyboard")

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
    status = small_font.render("Move eyes LEFT / RIGHT | Blink to select", True, (180,180,180))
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

            shadow = rect.copy()
            shadow.y += 6
            pygame.draw.rect(win, (0,0,0), shadow, border_radius=12)

            if r == row and c == col:
                pygame.draw.rect(win, HOVER, rect, border_radius=12)
                pygame.draw.rect(win, GLOW, rect, 3, border_radius=12)
            else:
                pygame.draw.rect(win, KEY, rect, border_radius=12)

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

    # -------- MOVE CURSOR --------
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

    # -------- BLINK SELECT --------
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
ser.close()