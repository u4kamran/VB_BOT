from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import pyodbc

app = Flask(__name__)
CORS(app)


def get_connection():
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=SHAHEENHP;"
            "DATABASE=NAHSL2526;"
            "Trusted_Connection=yes;",
            timeout=5
        )
        return conn
    except Exception as e:
        print("DB ERROR:", str(e))
        return None

    
#def get_connection():
#    return pyodbc.connect(
#       "DRIVER={SQL Server};"
#        "SERVER=SHAHEENHPLT\\SQLEXPRESS;"
#        "SERVER=SHAHEENHP;"
#        "DATABASE=NAHSL2526;"
#          "UID=sa;"
#            "PWD=redgreen;",
#            timeout=5
        
#    )

@app.route('/dbtest')
def dbtest():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT GETDATE()")
        row = cursor.fetchone()
        conn.close()

        return jsonify({
            "status": "success",
            "server_time": str(row[0])
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

@app.route('/')
def home():
    return "SQL Bridge Server Running OK"

@app.route('/test')
def test():
    return jsonify({
        "status": "ok",
        "message": "SQL Bridge Working"
    })

##@app.route('/search_accounts')
##def search_accounts():
##
##    try:
##        q = request.args.get('q', '').strip()
##
##        if not q:
##            return jsonify([])
##
##        conn = get_connection()
##        cursor = conn.cursor()
##
##        cursor.execute("""
##            SELECT TOP 20 AC_ID, AC_TITLE
##            FROM gl0001
##            WHERE AC_TITLE LIKE ?
##               OR AC_ID LIKE ?
##            ORDER BY AC_TITLE
##        """, f"%{q}%", f"%{q}%")
##
##        rows = cursor.fetchall()
##        conn.close()
##
##        results = []
##
##        for row in rows:
##            results.append({
##                "ac_id": str(row.AC_ID),
##                "ac_title": str(row.AC_TITLE)
##            })
##
##        return jsonify(results)
##
##    except Exception as e:
##        return jsonify({
##            "status": "error",
##            "message": str(e)
##        })

@app.route('/search_accounts')
def search_accounts():
    try:
        q = request.args.get('q', '').strip()

        if q == '':
            return jsonify([])

        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            SELECT TOP 20 AC_ID, AC_TITLE
            FROM gl0001
            WHERE AC_LEVEL = 4
              AND (
                    AC_TITLE LIKE ?
                    OR AC_ID LIKE ?
                  )
            ORDER BY AC_TITLE
        """

        cursor.execute(sql, '%' + q + '%', '%' + q + '%')

        rows = cursor.fetchall()
        conn.close()

        results = []

        for row in rows:
            results.append({
                "ac_id": str(row[0]),
                "ac_title": str(row[1])
            })

        return jsonify(results)

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })


@app.route('/create_task')
def create_task():
    conn = None

    try:
        action = request.args.get('action')
        start_code = request.args.get('start')
        end_code = request.args.get('end')

        if not action:
            return jsonify({
                "status": "error",
                "message": "action is required"
            }), 400

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO bot_tasks
            (action, start_code, end_code, status)
            VALUES (?, ?, ?, ?)
        """, action, start_code, end_code, 'pending')

        conn.commit()

        return jsonify({
            "status": "success",
            "message": "Task inserted"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if conn:
            conn.close()

@app.route('/task_form')
def task_form():
    return render_template_string('''
    <html>
    <head>
        <title>Task Creator</title>
    </head>
    <body>
        <h2>Create ERP Task</h2>
        <form action="/create_task" method="get">
            <label>Action:</label><br>
            <input type="text" name="action"><br><br>

            <label>Start Code:</label><br>
            <input type="text" name="start"><br><br>

            <label>End Code:</label><br>
            <input type="text" name="end"><br><br>

            <input type="submit" value="Create Task">
        </form>
    </body>
    </html>
    ''')

@app.route('/create_task_voucher')
def create_task_voucher():

    conn = None

    try:
        book_id = request.args.get('book_id')
        voucher_type = request.args.get('voucher_type')
        voucher_date = request.args.get('voucher_date')
        account_id = request.args.get('account_id')
        narration = request.args.get('narration')
        reference = request.args.get('reference')
        amount = request.args.get('amount')
        remarks = request.args.get('remarks')

        if not book_id:
            return jsonify({"status": "error", "message": "Book ID required"}), 400

        if not voucher_type:
            return jsonify({"status": "error", "message": "Voucher Type required"}), 400

        if not voucher_date:
            return jsonify({"status": "error", "message": "Voucher Date required"}), 400

        if not account_id:
            return jsonify({"status": "error", "message": "Account ID required"}), 400

        if not amount:
            return jsonify({"status": "error", "message": "Amount required"}), 400

        parts = voucher_date.split('-')

        if len(parts) != 3:
            return jsonify({
                "status": "error",
                "message": "Date must be DD-MM-YYYY"
            }), 400

        month = int(parts[1])

        if month >= 7:
            fiscal_id = month - 6
        else:
            fiscal_id = month + 6

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO bot_tasks
            (
                action,
                status,
                book_id,
                fiscal_id,
                voucher_type,
                voucher_date,
                account_id,
                narration,
                reference,
                amount,
                remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            'voucher_entry',
            'pending',
            book_id,
            fiscal_id,
            voucher_type,
            voucher_date,
            account_id,
            narration,
            reference,
            amount,
            remarks
        )

        conn.commit()

        return jsonify({
            "status": "success",
            "message": "Voucher task inserted"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

 


    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
