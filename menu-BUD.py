import pyautogui
import subprocess
import time

# ==========================================
# OPEN VB6 SOFTWARE
# ==========================================

print("Opening VB6 Software...")

# subprocess.Popen(r"\\shaheenhp\backup\vbbot.exe")

subprocess.Popen(r"E:\automationagent\vbbot.exe")

time.sleep(5)

# ==========================================
# LOGIN
# ==========================================

print("Entering Login ID...")

pyautogui.write("sa", interval=0.1)

time.sleep(1)

pyautogui.press("tab")

print("Entering Password...")

pyautogui.write("ABC.123", interval=0.2)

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

pyautogui.hotkey('ctrl','m')


time.sleep(1)

print("TB Date To Date Opened")

print("Entering Strating code  ...")


#pyautogui.hotkey('shift','home')
pyautogui.press("delete")
pyautogui.write("20010001", interval=0.1)


time.sleep(1)

pyautogui.press("tab")

print("Entering Ending Code ...")

#pyautogui.hotkey('shift','end')
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")
pyautogui.press("delete")


pyautogui.write("20010010", interval=0.1)

pyautogui.hotkey('alt','p')

#pyautogui.press("tab")
#pyautogui.press("tab")
#pyautogui.press("tab")
#pyautogui.press("tab")
#pyautogui.press("tab")
#pyautogui.press("tab")

#pyautogui.press("enter")
