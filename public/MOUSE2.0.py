import socket
import json
import threading
import pyautogui


# ============================================================
# SOCKET
# SAME METHOD AS YOUR KEYBOARD
# ============================================================

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

sock.connect(("127.0.0.1", 9000))

sock.setblocking(False)


# ============================================================
# VARIABLES
# ============================================================

signal_value = 0


# ============================================================
# SOCKET DATA THREAD
# ============================================================

def receive_data():

    global signal_value

    buffer = ""

    while True:

        try:

            data = sock.recv(1024)

            if not data:
                continue

            buffer += data.decode(
                errors="ignore"
            )

            while "\n" in buffer:

                line, buffer = buffer.split(
                    "\n",
                    1
                )

                if not line.strip():
                    continue

                data = json.loads(line)

                # ============================================
                # GET SIGNAL VALUE
                # ============================================

                signal_value = int(
                    data.get("signal", 0)
                )

                print(signal_value)


        except BlockingIOError:

            pass

        except Exception:

            pass


# Start socket receiver
threading.Thread(
    target=receive_data,
    daemon=True
).start()


# ============================================================
# MOUSE PARAMETERS
# ============================================================

BASELINE = 520

UP_THRESHOLD = 620

DOWN_THRESHOLD = 420

CLICK_THRESHOLD = 750


print("BCI Mouse Started")


# ============================================================
# MOUSE CONTROL
# ============================================================

while True:

    value = signal_value


    # ========================================================
    # YOUR ORIGINAL LOGIC
    # ========================================================

    if value > UP_THRESHOLD:

        pyautogui.moveRel(
            0,
            -30
        )

        print("UP")


    elif value < DOWN_THRESHOLD:

        pyautogui.moveRel(
            0,
            30
        )

        print("DOWN")


    elif value > CLICK_THRESHOLD:

        pyautogui.click()

        print("CLICK")