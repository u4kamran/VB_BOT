import pyodbc
import pyautogui
import subprocess
import time
import psutil

# ==========================================
# ERP SETTINGS
# ==========================================

ERP_PATH = r"E:\automationagent\vbbot.exe"

LOGIN_ID = "sa"
PASSWORD = "ABC.123"

# ==========================================
# SQL CONNECTION
# ==========================================

SQL_CONN = (
    "DRIVER={SQL Server};"
    "SERVER=SHAHEENHPLT\\SQLEXPRESS;"
    "DATABASE=NAHSL2526;"
    "Trusted_Connection=yes;"
)

# ==========================================
# CHECK ERP RUNNING
# ==========================================

def is_erp_running():

    for process in psutil.process_iter(['name']):

        try:

            if process.info['name']:

                if process.info['name'].lower() == 'vbbot.exe':
                    return True

        except:
            pass

    return False

# ==========================================
# LOGGING
# ==========================================

def log(msg):

    print(f"[BOT] {msg}")

# ==========================================
# CLEAR FIELD
# ==========================================

def clear_field():

    pyautogui.press('home')

    time.sleep(0.2)

    for i in range(15):

        pyautogui.press('delete')

# ==========================================
# SQL CONNECTION
# ==========================================

def get_connection():

    return pyodbc.connect(SQL_CONN)

# ==========================================
# GET PENDING TASK
# ==========================================

def get_pending_task():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        SELECT TOP 1

            task_id,
            action,
            start_code,
            end_code

        FROM bot_tasks

        WHERE status='pending'

        ORDER BY task_id

    """)

    row = cursor.fetchone()

    conn.close()

    return row

# ==========================================
# MARK PROCESSING
# ==========================================

def mark_processing(task_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        UPDATE bot_tasks

        SET
            status='processing',
            started_at=GETDATE()

        WHERE task_id=?

    """, task_id)

    conn.commit()

    conn.close()

# ==========================================
# MARK COMPLETED
# ==========================================

def mark_completed(task_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        UPDATE bot_tasks

        SET
            status='completed',
            completed_at=GETDATE()

        WHERE task_id=?

    """, task_id)

    conn.commit()

    conn.close()

# ==========================================
# MARK FAILED
# ==========================================

def mark_failed(task_id, error_message):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        UPDATE bot_tasks

        SET
            status='failed',
            error_message=?

        WHERE task_id=?

    """, error_message, task_id)

    conn.commit()

    conn.close()

# ==========================================
# LOGIN ERP
# ==========================================

def login_erp():

    pyautogui.write(LOGIN_ID, interval=0.1)

    pyautogui.press("tab")

    pyautogui.write(PASSWORD, interval=0.1)

    pyautogui.press("enter")

    time.sleep(5)

# ==========================================
# OPEN ERP
# ==========================================

def open_erp():

    log("Opening ERP...")

    subprocess.Popen(ERP_PATH)

    time.sleep(5)

    login_erp()

# ==========================================
# TB DATE TO DATE
# ==========================================

def run_tb_date_to_date(start_code, end_code):

    log("Running TB Date To Date")

    pyautogui.hotkey('ctrl', 'm')

    time.sleep(2)

    clear_field()

    pyautogui.write(start_code, interval=0.1)

    pyautogui.press("tab")

    clear_field()

    pyautogui.write(end_code, interval=0.1)

    pyautogui.hotkey('alt', 'p')

# ==========================================
# LEDGER REPORT
# ==========================================

def run_ledger_report(start_code, end_code):

    log("Ledger report not implemented yet")


    pyautogui.hotkey('ctrl', 'l')

    time.sleep(2)

    clear_field()

    pyautogui.write(start_code, interval=0.1)

    pyautogui.press("tab")

    clear_field()

    pyautogui.write(end_code, interval=0.1)

    pyautogui.hotkey('alt', 'p')

# ==========================================
# CUSTOMER STATEMENT
# ==========================================

def run_customer_statement(start_code, end_code):

    log("Customer statement not implemented yet")

# ==========================================
# MAIN LOOP
# ==========================================

while True:

    task_id = None

    try:

        task = get_pending_task()

        if not task:

            print("No pending task...")

            time.sleep(5)

            continue

        task_id = task.task_id
        action = task.action
        start_code = task.start_code
        end_code = task.end_code

        log(f"Task Found: {task_id}")

        mark_processing(task_id)

        # ==========================================
        # ERP CHECK
        # ==========================================

        if not is_erp_running():

            log("ERP not running")

            open_erp()

        else:

            log("ERP already running")

        # ==========================================
        # ACTIONS
        # ==========================================

        if action == "tb_date_to_date":

            run_tb_date_to_date(start_code, end_code)

        elif action == "ledger_report":

            run_ledger_report(start_code, end_code)

        elif action == "customer_statement":

            run_customer_statement(start_code, end_code)

        else:

            raise Exception(f"Unknown action: {action}")

        # ==========================================
        # COMPLETE
        # ==========================================

        mark_completed(task_id)

        log("Task Completed Successfully")

    except Exception as e:

        print("ERROR:", e)

        if task_id:

            mark_failed(task_id, str(e))

    time.sleep(5)