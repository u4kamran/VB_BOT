import pyautogui
import subprocess
import time

ERP_PATH = r"E:\automationagent\vbbot.exe"

LOGIN_ID = "sa"
PASSWORD = "ABC.123"

START_CODE = "20010001"
END_CODE = "20010010"


def log(msg):
    print(f"[BOT] {msg}")



def clear_field():
    pyautogui.press('home')
    time.sleep(0.2)

    for i in range(20):
        pyautogui.press('delete')


try:
    log("Opening ERP...")

    subprocess.Popen(ERP_PATH)

    time.sleep(5)

    log("Entering Login ID...")
    pyautogui.write(LOGIN_ID, interval=0.1)

    pyautogui.press("tab")

    log("Entering Password...")
    pyautogui.write(PASSWORD, interval=0.2)

    pyautogui.press("enter")

    log("Waiting for main screen...")
    time.sleep(5)

    log("Opening TB Date to Date...")
    pyautogui.hotkey('ctrl', 'm')

    time.sleep(2)

    log("Entering Start Code...")
    clear_field()
    pyautogui.write(START_CODE, interval=0.1)

    pyautogui.press("tab")

    log("Entering End Code...")
    clear_field()
    pyautogui.write(END_CODE, interval=0.1)

    log("Printing...")
    pyautogui.hotkey('alt', 'p')

    log("Task Completed Successfully")

except Exception as e:
    log(f"ERROR: {e}")