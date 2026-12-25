
import time
import requests
import pyautogui

# ================= CONFIGURATION =================
SERVER_URL = "http://127.0.0.1:3000/data"

MOVE_PIXELS = 8       # Pixels per movement step
POLL_INTERVAL = 0.03  # Poll interval in seconds
pyautogui.FAILSAFE = True

print("===================================")
print("       BCI MOUSE CONTROLLER")
print("===================================")
print("LEFT signal    -> Move mouse left")
print("RIGHT signal   -> Move mouse right")
print("NEUTRAL signal -> Stop movement")
print("Move mouse to top-left corner to stop.")
print("Press Ctrl+C in this terminal to exit.")
print()

last_status = None

try:
    while True:
        try:
            response = requests.get(SERVER_URL, timeout=1)
            response.raise_for_status()
            data = response.json()

            if not data.get("connected", False):
                if last_status != "offline":
                    print("ESP8266 is offline; mouse stopped.")
                    last_status = "offline"
                time.sleep(0.2)
                continue

            direction = data.get("dir", "NEUTRAL").upper()

            if direction == "LEFT":
                pyautogui.moveRel(
                    -MOVE_PIXELS, 0, duration=0
                )
            elif direction == "RIGHT":
                pyautogui.moveRel(
                    MOVE_PIXELS, 0, duration=0
                )

            if direction != last_status:
                print("Direction:", direction)
                last_status = direction

        except requests.RequestException:
            if last_status != "server_error":
                print("Cannot reach server. Check server.js.")
                last_status = "server_error"
            time.sleep(0.5)

        time.sleep(POLL_INTERVAL)

except KeyboardInterrupt:
    print("\nBCI mouse controller stopped.")

finally:
    print("Program exited.")
