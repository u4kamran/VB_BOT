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

pyautogui.FAILSAFE = True

# ==========================================
# SQL CONNECTION
# ==========================================

SQL_CONN = (
    "DRIVER={SQL Server};"
    #"SERVER=SHAHEENHPLT\\SQLEXPRESS;"
    "SERVER=SHAHEENHP;"
    "DATABASE=NAHSL2526;"
    "Trusted_Connection=yes;"
)

# ==========================================
# LOG
# ==========================================

def log(msg):
    print(f"[BOT] {msg}")

# ==========================================
# DB
# ==========================================

def get_connection():
    return pyodbc.connect(SQL_CONN)

# ==========================================
# ERP CHECK
# ==========================================

def is_erp_running():

    for process in psutil.process_iter(['name']):
        try:
            if process.info['name'] and process.info['name'].lower() == 'vbbot.exe':
                return True
        except:
            pass

    return False

# ==========================================
# FIELD CLEAR
# ==========================================

def clear_field():
    pyautogui.press('home')
    time.sleep(0.2)

    for _ in range(20):
        pyautogui.press('delete')

# ==========================================
# ERP LOGIN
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
# GET TASK
# ==========================================

def get_pending_task():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT TOP 1
            task_id,
            action,
            start_code,
            end_code,
            book_id,
            fiscal_id,
            voucher_type,
            voucher_date,
            account_id,
            narration,
            reference,
            amount,
            remarks
        FROM bot_tasks
        WHERE status='pending'
        ORDER BY task_id
    """)

    row = cursor.fetchone()
    conn.close()

    return row

# ==========================================
# STATUS
# ==========================================

def mark_processing(task_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE bot_tasks
        SET status='processing',
            started_at=GETDATE()
        WHERE task_id=?
    """, task_id)

    conn.commit()
    conn.close()

def mark_completed(task_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE bot_tasks
        SET status='completed',
            completed_at=GETDATE()
        WHERE task_id=?
    """, task_id)

    conn.commit()
    conn.close()

def mark_failed(task_id, error_message):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE bot_tasks
        SET status='failed',
            error_message=?
        WHERE task_id=?
    """, error_message, task_id)

    conn.commit()
    conn.close()

# ==========================================
# REPORTS
# ==========================================

def run_tb_date_to_date(start_code, end_code):

    log("Running TB Date To Date")

    pyautogui.hotkey('ctrl', 'm')
    time.sleep(2)

    clear_field()
    pyautogui.write(str(start_code), interval=0.1)

    pyautogui.press("tab")

    clear_field()
    pyautogui.write(str(end_code), interval=0.1)

    pyautogui.hotkey('alt', 'p')

def run_ledger_report(start_code, end_code):

    log("Running Ledger Report")

    pyautogui.hotkey('ctrl', 'l')
    time.sleep(2)

    clear_field()
    pyautogui.write(str(start_code), interval=0.1)

    pyautogui.press("tab")

    clear_field()
    pyautogui.write(str(end_code), interval=0.1)

    pyautogui.hotkey('alt', 'p')

# ==========================================
# VOUCHER
# ==========================================

def run_voucher_entry(task):

    log("Running Voucher Entry")

    pyautogui.hotkey('ctrl', 'j')
    time.sleep(2)

    # Book ID
    clear_field()
    pyautogui.write(str(task.book_id), interval=0.1)
    pyautogui.press('tab')
    time.sleep(0.5)

    # Fiscal
    clear_field()
    pyautogui.write(str(task.fiscal_id), interval=0.1)
    pyautogui.press('tab')
    time.sleep(0.5)

    # Voucher Type
    voucher_type = str(task.voucher_type).lower()

    if voucher_type == "payment":
        pyautogui.hotkey('alt', 'p')

    elif voucher_type == "receipt":
        pyautogui.hotkey('alt', 'r')

    elif voucher_type == "jv":
        pyautogui.hotkey('alt', 'j')

    time.sleep(0.1)

    # Date
    #clear_field()
    #pyautogui.write(str(task.voucher_date), interval=0.1)
    #time.sleep(1)
	
    # Date

    #pyautogui.press('tab')
    #time.sleep(1)
    #pyautogui.press('tab')
    #time.sleep(1)

    pyautogui.click(913, 339)
    time.sleep(0.5)
    
    parts = str(task.voucher_date).split('-')

    day = parts[0]
    month = parts[1]
    year = parts[2]

    #clear_field()
    pyautogui.write(day, interval=0.5)
    pyautogui.press('right')

    #clear_field()
    pyautogui.write(month, interval=0.5)
    pyautogui.press('right')

    #clear_field()
    pyautogui.write(year, interval=0.5)

    time.sleep(1)



    # Detail
    pyautogui.hotkey('alt', 'a')
    time.sleep(2)

    # Account
    clear_field()
    pyautogui.write(str(task.account_id), interval=0.1)
    pyautogui.press('tab')
    time.sleep(0.5)

    # Narration
    pyautogui.write(str(task.narration or ""), interval=0.05)
    pyautogui.press('f5')
    time.sleep(0.5)
    
    pyautogui.press('tab')
    time.sleep(0.5)

    # Reference
    pyautogui.write(str(task.reference or ""), interval=0.05)
    pyautogui.press('tab')
    time.sleep(0.5)

    # Amount
    clear_field()
    pyautogui.write(str(task.amount), interval=0.1)
    pyautogui.press('tab')
    time.sleep(1)

    # Save first
    pyautogui.hotkey('alt', 's')
    time.sleep(2)

    # Auto system entry
    pyautogui.hotkey('alt', 'e')
    time.sleep(2)

    # Save system
    pyautogui.hotkey('alt', 's')
    time.sleep(2)

    # Close detail
    pyautogui.hotkey('alt', 'c')
    time.sleep(2)

    # Remarks
    #pyautogui.write(str(task.remarks or ""), interval=0.05)
    #time.sleep(1)

    # Final save
    pyautogui.hotkey('alt', 's')
    time.sleep(3)

# ==========================================
# MAIN LOOP
# ==========================================

while True:

    task_id = None

    try:

        task = get_pending_task()

        if not task:
            log("No pending task...")
            time.sleep(5)
            continue

        task_id = task.task_id
        action = task.action

        log(f"Task Found: {task_id} | {action}")

        mark_processing(task_id)

        if not is_erp_running():
            log("ERP not running")
            open_erp()
        else:
            log("ERP already running")

        if action == "tb_date_to_date":
            run_tb_date_to_date(task.start_code, task.end_code)

        elif action == "ledger_report":
            run_ledger_report(task.start_code, task.end_code)

        elif action == "voucher_entry":
            run_voucher_entry(task)

        else:
            raise Exception(f"Unknown action: {action}")

        mark_completed(task_id)
        log("Task completed")

    except Exception as e:

        log(f"ERROR: {e}")

        if task_id:
            mark_failed(task_id, str(e))

    time.sleep(5)
