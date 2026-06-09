import requests
import pyautogui
import time
import os

URL = "https://ahsteellab.com/api/get_command.php"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
    "Accept": "application/json,text/html",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive"
}

while True:

    try:

        response = requests.get(URL, headers=headers)

        print("STATUS CODE:", response.status_code)

        print("RAW RESPONSE:")
        print(response.text)

        data = response.json()

        action = data["action"]

        print("Command Received:", action)

        if action == "open_notepad":

            os.system("start notepad")

            print("Notepad Opened")

        time.sleep(5)

    except Exception as e:

        print("Error:", e)

    time.sleep(3)