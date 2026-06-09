import pyautogui
import subprocess
import time

print("Opening VB6 Software...")

subprocess.Popen(r"\\shaheenhp\backup\vb_bot.exe")

# Wait for window to fully load
time.sleep(5)

print("Entering Login ID...")

pyautogui.write("sa", interval=0.1)

time.sleep(1)

pyautogui.press("tab")

print("Entering Password...")

pyautogui.write("a", interval=0.1)

time.sleep(1)

print("Pressing Enter...")

pyautogui.press("enter")

print("Login Completed Successfully")