import requests
import pyautogui
import subprocess
import time

API_URL = "https://ahsteellab.com/api/get_command.php"


def clear_field():
    pyautogui.press('home')
    time.sleep(0.2)

    for i in range(15):
        pyautogui.press('delete')


print("Getting command from website...")

response = requests.get(
    API_URL,
    headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
        "Accept": "application/json,text/html,*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
        "Cache-Control": "no-cache"
    }
)

print("STATUS:", response.status_code)

if response.status_code != 200:
    print("Website blocked request")
    print(response.text)
    exit()

data = response.json()


action = data["action"]
erp_path = data["erp_path"]
login_id = data["login_id"]
password = data["password"]
start_code = data["start_code"]
end_code = data["end_code"]

print("Opening ERP...")

subprocess.Popen(erp_path)

time.sleep(5)

print("Logging in...")

pyautogui.write(login_id, interval=0.1)

pyautogui.press("tab")

pyautogui.write(password, interval=0.1)

pyautogui.press("enter")

time.sleep(5)

if action == "tb_date_to_date":

    pyautogui.hotkey('ctrl', 'm')

    time.sleep(2)

    clear_field()
    pyautogui.write(start_code, interval=0.1)

    pyautogui.press("tab")

    clear_field()
    pyautogui.write(end_code, interval=0.1)

    pyautogui.hotkey('alt', 'p')

print("Task Completed")