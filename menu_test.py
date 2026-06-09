import pyautogui
import subprocess
import time

# ==========================================
# OPEN VB6 SOFTWARE
# ==========================================

print("Opening VB6 Software...")

subprocess.Popen(r"\\shaheenhp\backup\vbbot.exe")

time.sleep(5)

# ==========================================
# LOGIN
# ==========================================

print("Entering Login ID...")

pyautogui.write("sa", interval=0.1)

time.sleep(1)

pyautogui.press("tab")

print("Entering Password...")

pyautogui.write("a", interval=0.1)

time.sleep(1)

pyautogui.press("enter")

print("Login Successful")

# ==========================================
# WAIT FOR MAIN SCREEN
# ==========================================

time.sleep(5)

# ==========================================
# OPEN REPORTS MENU
# ==========================================

print("Opening Reports Menu...")

pyautogui.press("alt")

time.sleep(1)

# MOVE TO REPORTS
pyautogui.press("right")
pyautogui.press("right")
pyautogui.press("right")
pyautogui.press("right")

time.sleep(1)

pyautogui.press("enter")

# ==========================================
# GO TO TRIAL BALANCE
# ==========================================

time.sleep(2)

pyautogui.press("down")
pyautogui.press("down")
pyautogui.press("down")

time.sleep(1)

pyautogui.press("right")

print("Trial Balance Menu Opened")

# ==========================================
# SELECT TB DATE TO DATE
# ==========================================

time.sleep(2)

# MOVE TO TB DATE TO DATE
pyautogui.press("down")
pyautogui.press("down")
pyautogui.press("down")
pyautogui.press("down")
pyautogui.press("down")
pyautogui.press("down")

time.sleep(1)

pyautogui.press("enter")

print("TB Date To Date Opened")


print("Entering Strating code  ...")

pyautogui.write("20010001", interval=0.1)

time.sleep(1)

pyautogui.press("tab")

print("Entering Ending Code ...")

pyautogui.write("20010010", interval=0.1)

pyautogui.press("tab")
pyautogui.press("tab")
pyautogui.press("tab")
pyautogui.press("tab")
pyautogui.press("tab")
pyautogui.press("tab")

pyautogui.press("enter")
