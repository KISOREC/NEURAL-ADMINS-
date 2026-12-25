import serial
import pyautogui

ser = serial.Serial('COM5',115200)

BASELINE = 520
UP_THRESHOLD = 620
DOWN_THRESHOLD = 420
CLICK_THRESHOLD = 750

print("BCI Mouse Started")

while True:

    value = int(ser.readline().decode().strip())

    print(value)

    if value > UP_THRESHOLD:
        pyautogui.moveRel(0,-30)
        print("UP")

    elif value < DOWN_THRESHOLD:
        pyautogui.moveRel(0,30)
        print("DOWN")

    elif value > CLICK_THRESHOLD:
        pyautogui.click()
        print("CLICK")