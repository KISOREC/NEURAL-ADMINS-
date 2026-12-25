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
row, col = 0, 0
typed_text = ""
last_eye_action = "NEUTRAL"
last_blink_state = False
last_move_time = 0.0
MOVE_COOLDOWN = 0.18

def draw():
    win.fill(BG)
    title = big_font.render("Blink Controlled Keyboard", True, GLOW)
    win.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

    box = pygame.Rect(50, 70, WIDTH - 100, 80)
    pygame.draw.rect(win, (20, 20, 40), box, border_radius=15)
    pygame.draw.rect(win, GLOW, box, 2, border_radius=15)

    shown_text = typed_text[-45:]
    text_surface = big_font.render(shown_text, True, TEXT)
    win.blit(text_surface, (box.x + 10, box.y + 20))

    status = small_font.render(
        f"{serial_status} | Move eyes LEFT/RIGHT; blink to select",
        True, (180, 180, 180)
    )
    win.blit(status, (50, 160))

    start_x, start_y = 60, 200
    key_w, key_h = 90, 70

    for r in range(rows):
        for c in range(len(keys[r])):
            x = start_x + c * (key_w + 12)
            y = start_y + r * (key_h + 12)
            rect = pygame.Rect(x, y, key_w, key_h)
            shadow = rect.copy()
            shadow.y += 6
            pygame.draw.rect(win, (0, 0, 0), shadow, border_radius=12)

            if r == row and c == col:
                pygame.draw.rect(win, HOVER, rect, border_radius=12)
                pygame.draw.rect(win, GLOW, rect, 3, border_radius=12)
            else:
                pygame.draw.rect(win, KEY, rect, border_radius=12)

            label = font.render(keys[r][c], True, TEXT)
            win.blit(label, (
                x + key_w // 2 - label.get_width() // 2,
                y + key_h // 2 - label.get_height() // 2
            ))

    pygame.display.flip()

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Keyboard backup controls for testing while offline.
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                eye_state = "LEFT"
            elif event.key == pygame.K_RIGHT:
                eye_state = "RIGHT"
            elif event.key == pygame.K_SPACE:
                blink = True
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                eye_state = "NEUTRAL"
            elif event.key == pygame.K_SPACE:
                blink = False

    with state_lock:
        current_blink = blink
        current_eye = eye_state

    # Move once when a direction begins, with a short cooldown to prevent rapid repeats.
    now = time.monotonic()
    if current_eye in ("LEFT", "RIGHT") and now - last_move_time >= MOVE_COOLDOWN:
        if current_eye == "RIGHT":
            col += 1
            if col >= len(keys[row]):
                col = 0
                row = (row + 1) % rows
        else:
            col -= 1
            if col < 0:
                row = (row - 1) % rows
                col = len(keys[row]) - 1
        last_move_time = now

    # Select only on a rising edge so one held blink doesn't type repeatedly.
    if current_blink and not last_blink_state:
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

    last_blink_state = current_blink
    draw()

pygame.quit()
