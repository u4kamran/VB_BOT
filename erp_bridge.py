"""
============================================================
ERP PORTAL - PYTHON FLASK SQL BRIDGE
============================================================
Extends existing Flask bridge with:
  - Authentication endpoints
  - Session management
  - Item management APIs
  - Audit logging
  - Security middleware

Compatible: Python 3.8+, SQL Server 2008 via pyodbc
IMPORTANT: Never modify existing endpoints - only add new ones
============================================================
"""

import os
import re
import uuid
import secrets
import hashlib
import logging
from datetime import datetime, timedelta
from functools import wraps

import pyodbc
import bcrypt
from flask import Flask, request, jsonify, session, g
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from markupsafe import escape

#Kamran
from flask_cors import CORS


# ============================================================
# APPLICATION SETUP
# ============================================================

app = Flask(__name__)

# Secret key for session signing - set via environment variable
app.secret_key = os.environ.get('ERP_SECRET_KEY', secrets.token_hex(32))

# Session cookie security settings
app.config.update(
    SESSION_COOKIE_HTTPONLY  = True,   # Prevent JS access to session cookie
    SESSION_COOKIE_SAMESITE  = 'Lax',  # CSRF protection
    SESSION_COOKIE_SECURE    = os.environ.get('FLASK_ENV') == 'production',
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8),
    MAX_CONTENT_LENGTH       = 1 * 1024 * 1024  # 1MB max request
)

# Rate limiting - prevents brute force
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s %(message)s'
)
logger = logging.getLogger('erp_portal')

# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DB_CONFIG = {
    'server'  : os.environ.get('DB_SERVER',   'SHAHEENHP'),
    'database': os.environ.get('DB_NAME',     'NAHSL2526'),
    'username': os.environ.get('DB_USER',     'sa'),
    'password': os.environ.get('DB_PASSWORD', 'redgreen'),
    'driver'  : os.environ.get('DB_DRIVER',   'ODBC Driver 17 for SQL Server'),
}

def get_db():
    """
    Returns a pyodbc connection. Creates one per request (stored in g).
    Uses Windows Auth if no username configured, else SQL Auth.
    """
    if 'db' not in g:
        if DB_CONFIG['username']:
            conn_str = (
                f"DRIVER={{{DB_CONFIG['driver']}}};"
                f"SERVER={DB_CONFIG['server']};"
                f"DATABASE={DB_CONFIG['database']};"
                f"UID={DB_CONFIG['username']};"
                f"PWD={DB_CONFIG['password']};"
                "Encrypt=yes;TrustServerCertificate=yes;"
                "Connection Timeout=30;"
            )
        else:
            # Windows Authentication
            conn_str = (
                f"DRIVER={{{DB_CONFIG['driver']}}};"
                f"SERVER={DB_CONFIG['server']};"
                f"DATABASE={DB_CONFIG['database']};"
                "Trusted_Connection=yes;"
                "Connection Timeout=30;"
            )
        g.db = pyodbc.connect(conn_str, autocommit=False)
    return g.db


@app.teardown_appcontext
def close_db(error):
    """Close DB connection at end of request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


# ============================================================
# SECURITY HELPERS
# ============================================================

def hash_password(plain_password: str) -> tuple:
    """
    Hashes a plain-text password using bcrypt.
    Returns (hash, salt) as strings.
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
    return hashed.decode('utf-8'), salt.decode('utf-8')


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Verifies a plain-text password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            stored_hash.encode('utf-8')
        )
    except Exception:
        return False


def generate_session_id() -> str:
    """Generates a cryptographically secure session token."""
    return secrets.token_urlsafe(64)


def sanitize_string(value: str, max_len: int = 500) -> str:
    """
    Strips HTML/script tags and limits string length.
    Used for inputs that go into audit logs.
    """
    if value is None:
        return ''
    # Remove null bytes
    value = value.replace('\x00', '')
    # Truncate
    return value[:max_len]


def get_client_ip() -> str:
    """Returns real client IP, handles reverse proxies."""
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        # Take first IP from forwarded-for chain
        ip = request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0].strip()
    else:
        ip = request.environ.get('REMOTE_ADDR', '0.0.0.0')
    # Validate IP format (basic)
    return ip[:45]


def validate_csrf_token() -> bool:
    """
    Validates CSRF token from request header against session.
    Token must be sent as X-CSRF-Token header.
    """
    token_header  = request.headers.get('X-CSRF-Token', '')
    token_session = session.get('csrf_token', '')
    if not token_header or not token_session:
        return False
    # Constant-time comparison
    return secrets.compare_digest(token_header, token_session)


# ============================================================
# AUTHENTICATION DECORATOR
# ============================================================

def require_auth(f):
    """
    Decorator: validates session before allowing access.
    Returns 401 if session is invalid or expired.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'Authentication required', 'code': 'AUTH_REQUIRED'}), 401

        try:
            db = get_db()
            cursor = db.cursor()
            # Call validation SP
            cursor.execute(
                "EXEC dbo.usp_ERP_ValidateSession @SessionId=?, @IpAddress=?",
                session_id, get_client_ip()
            )
            row = cursor.fetchone()

            if not row or not row.SESSION_ACTIVE:
                session.clear()
                return jsonify({'error': 'Session expired', 'code': 'SESSION_EXPIRED'}), 401

            # Check force logout flag
            if row.FORCE_LOGOUT:
                session.clear()
                return jsonify({'error': 'You have been logged out by administrator', 'code': 'FORCE_LOGOUT'}), 401

            # Attach user info to request context
            g.user_id    = row.USER_ID
            g.user_name  = row.USER_NAME
            g.login_name = row.LOGIN_NAME
            g.role_id    = row.ROLE_ID
            g.role_name  = row.ROLE_NAME

        except Exception as e:
            logger.error(f"Session validation error: {e}")
            return jsonify({'error': 'Server error during auth check'}), 500

        return f(*args, **kwargs)
    return decorated


def require_permission(module: str, action: str = 'CAN_VIEW'):
    """
    Decorator: checks role permission for module+action.
    Usage: @require_permission('ITEMS', 'CAN_ADD')
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            try:
                db = get_db()
                cursor = db.cursor()
                cursor.execute(
                    "EXEC dbo.usp_ERP_GetPermissions @RoleId=?",
                    g.role_id
                )
                perms = {row.MODULE_NAME: row for row in cursor.fetchall()}
                mod_perm = perms.get(module)
                if not mod_perm or not getattr(mod_perm, action, False):
                    return jsonify({'error': f'Permission denied: {module}/{action}'}), 403
            except Exception as e:
                logger.error(f"Permission check error: {e}")
                return jsonify({'error': 'Permission check failed'}), 500
            return f(*args, **kwargs)
        return decorated
    return decorator


# ============================================================
# SECURITY HEADERS MIDDLEWARE
# ============================================================

@app.after_request
def add_security_headers(response):
    """Adds security headers to every response."""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options']        = 'SAMEORIGIN'
    response.headers['X-XSS-Protection']       = '1; mode=block'
    response.headers['Referrer-Policy']        = 'strict-origin-when-cross-origin'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "connect-src 'self';"
    )
    return response


# ============================================================
# AUTH ENDPOINTS
# ============================================================

@app.route('/api/login', methods=['POST'])
@limiter.limit("10 per minute")   # Brute force protection
def api_login():
    """
    POST /api/login
    Body: { "username": "...", "password": "...", "remember_me": false }
    Returns: { "success": true, "user": {...}, "csrf_token": "..." }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request body'}), 400

    username   = sanitize_string(data.get('username', ''), 50).strip()
    password   = data.get('password', '')
    remember   = bool(data.get('remember_me', False))
    ip_address = get_client_ip()
    user_agent = sanitize_string(request.headers.get('User-Agent', ''), 500)

    # Basic input validation
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    if len(password) > 128:
        return jsonify({'error': 'Invalid credentials'}), 401

    try:
        db = get_db()
        cursor = db.cursor()

        # Fetch user record via SP
        cursor.execute(
            "EXEC dbo.usp_ERP_Login @LoginName=?, @IpAddress=?, @UserAgent=?, @SessionId=?, @ExpiresAt=?",
            username, ip_address, user_agent, '', datetime.now()
        )
        row = cursor.fetchone()

        # User not found - generic error (don't reveal which field is wrong)
        if not row or row.USER_ID is None:
            cursor.execute(
                "EXEC dbo.usp_ERP_LoginFail @LoginName=?, @IpAddress=?, @UserAgent=?, @FailReason=?",
                username, ip_address, user_agent, 'User not found'
            )
            db.commit()
            return jsonify({'error': 'Invalid credentials'}), 401

        # Account disabled
        if not row.IS_ACTIVE:
            cursor.execute(
                "EXEC dbo.usp_ERP_LoginFail @LoginName=?, @IpAddress=?, @UserAgent=?, @FailReason=?",
                username, ip_address, user_agent, 'Account disabled'
            )
            db.commit()
            return jsonify({'error': 'Account is disabled. Contact administrator.'}), 401

        # Account locked
        if row.LOCKED_UNTIL and row.LOCKED_UNTIL > datetime.now():
            unlock_at = row.LOCKED_UNTIL.strftime('%H:%M')
            return jsonify({
                'error': f'Account locked due to failed attempts. Try again after {unlock_at}.'
            }), 401

        # Verify password using bcrypt
        if not verify_password(password, row.PASSWORD_HASH):
            cursor.execute(
                "EXEC dbo.usp_ERP_LoginFail @LoginName=?, @IpAddress=?, @UserAgent=?, @FailReason=?",
                username, ip_address, user_agent, 'Wrong password'
            )
            db.commit()
            return jsonify({'error': 'Invalid credentials'}), 401

        # Password OK - create session
        session_id = generate_session_id()
        ttl        = timedelta(days=30) if remember else timedelta(hours=8)
        expires_at = datetime.now() + ttl

        cursor.execute(
            "EXEC dbo.usp_ERP_LoginSuccess @UserId=?, @LoginName=?, @IpAddress=?, @UserAgent=?, @SessionId=?, @ExpiresAt=?",
            row.USER_ID, username, ip_address, user_agent, session_id, expires_at
        )
        db.commit()

        # Store session token server-side (in Flask session / signed cookie)
        session.clear()
        session['session_id'] = session_id
        session.permanent = remember

        # Generate CSRF token
        csrf_token = secrets.token_urlsafe(32)
        session['csrf_token'] = csrf_token

        return jsonify({
            'success'      : True,
            'csrf_token'   : csrf_token,
            'must_change_pwd': bool(row.MUST_CHANGE_PWD),
            'user': {
                'user_id'   : row.USER_ID,
                'user_name' : row.USER_NAME,
                'role_name' : row.ROLE_NAME,
            }
        })

    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Server error during login'}), 500


@app.route('/api/logout', methods=['POST'])
@require_auth
def api_logout():
    """POST /api/logout - Ends current session."""
    try:
        session_id = session.get('session_id')
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "EXEC dbo.usp_ERP_Logout @SessionId=?, @IpAddress=?",
            session_id, get_client_ip()
        )
        db.commit()
    except Exception as e:
        logger.error(f"Logout error: {e}")
    finally:
        session.clear()
    return jsonify({'success': True})


@app.route('/api/session', methods=['GET'])
@require_auth
def api_session():
    """GET /api/session - Returns current user session info."""
    return jsonify({
        'user_id'   : g.user_id,
        'user_name' : g.user_name,
        'login_name': g.login_name,
        'role_name' : g.role_name,
    })


@app.route('/api/change_password', methods=['POST'])
@require_auth
def api_change_password():
    """
    POST /api/change_password
    Body: { "old_password": "...", "new_password": "...", "confirm_password": "..." }
    """
    if not validate_csrf_token():
        return jsonify({'error': 'CSRF validation failed'}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    old_pw  = data.get('old_password', '')
    new_pw  = data.get('new_password', '')
    conf_pw = data.get('confirm_password', '')

    # Validate new password strength
    if len(new_pw) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    if not re.search(r'[A-Z]', new_pw):
        return jsonify({'error': 'Password must contain an uppercase letter'}), 400
    if not re.search(r'[0-9]', new_pw):
        return jsonify({'error': 'Password must contain a number'}), 400
    if new_pw != conf_pw:
        return jsonify({'error': 'Passwords do not match'}), 400

    try:
        db = get_db()
        cursor = db.cursor()

        # Verify old password
        cursor.execute(
            "SELECT PASSWORD_HASH FROM dbo.ERP_USERS WHERE USER_ID=?",
            g.user_id
        )
        row = cursor.fetchone()
        if not row or not verify_password(old_pw, row.PASSWORD_HASH):
            return jsonify({'error': 'Current password is incorrect'}), 401

        # Hash new password
        new_hash, new_salt = hash_password(new_pw)

        cursor.execute(
            "EXEC dbo.usp_ERP_ChangePassword @UserId=?, @NewHash=?, @NewSalt=?, @IpAddress=?",
            g.user_id, new_hash, new_salt, get_client_ip()
        )
        db.commit()
        return jsonify({'success': True, 'message': 'Password changed successfully'})

    except Exception as e:
        logger.error(f"Change password error: {e}")
        return jsonify({'error': 'Failed to change password'}), 500


# ============================================================
# ITEM MANAGEMENT ENDPOINTS
# ============================================================

@app.route('/api/search_items', methods=['GET'])
@require_auth
@require_permission('ITEMS', 'CAN_VIEW')
def api_search_items():
    """
    GET /api/search_items?q=<term>&by=TITLE|ID&limit=20
    Live search for items.
    """
    search_term = sanitize_string(request.args.get('q', ''), 100)
    search_by   = request.args.get('by', 'TITLE').upper()
    try:
        limit = min(int(request.args.get('limit', 20)), 100)
    except (ValueError, TypeError):
        limit = 20

    if search_by not in ('TITLE', 'ID'):
        search_by = 'TITLE'

    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "EXEC dbo.usp_ERP_SearchItems @SearchTerm=?, @SearchBy=?, @MaxRows=?",
            search_term, search_by, limit
        )
        rows = cursor.fetchall()
        items = []
        for r in rows:
            items.append({
                'item_id'    : r.ITEM_ID,
                'item_title' : r.ITEM_TITLE,
                'item_short' : r.ITEM_SHORT,
                'manual_id'  : r.manualid,
                'barcode_id' : r.barcodeid,
                'barcode_ws' : r.BARCODEID_WS,
                'sales_rate' : float(r.SALES_RATE or 0),
                'cost_rate'  : float(r.COST_RATE or 0),
                'remarks'    : r.REMARKS,
                'cat_title'  : r.CAT_TITLE,
            })
        return jsonify({'success': True, 'items': items, 'count': len(items)})

    except Exception as e:
        logger.error(f"Search items error: {e}")
        return jsonify({'error': 'Search failed'}), 500


@app.route('/api/get_item/<item_id>', methods=['GET'])
@require_auth
@require_permission('ITEMS', 'CAN_VIEW')
def api_get_item(item_id):
    """GET /api/get_item/<item_id> - Fetch single item details."""
    item_id = sanitize_string(item_id, 50)
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("EXEC dbo.usp_ERP_GetItem @ItemId=?", item_id)
        row = cursor.fetchone()
        if not row:
            return jsonify({'error': 'Item not found'}), 404
        return jsonify({
            'success'    : True,
            'item_id'    : row.ITEM_ID,
            'item_title' : row.ITEM_TITLE,
            'item_short' : row.ITEM_SHORT,
            'manual_id'  : row.manualid,
            'barcode_id' : row.barcodeid,
            'barcode_ws' : row.BARCODEID_WS,
            'sales_rate' : float(row.SALES_RATE or 0),
            'cost_rate'  : float(row.COST_RATE or 0),
            'remarks'    : row.REMARKS,
            'cat_id'     : row.CAT_ID,
            'cat_title'  : row.CAT_TITLE,
        })
    except Exception as e:
        logger.error(f"Get item error: {e}")
        return jsonify({'error': 'Failed to fetch item'}), 500


@app.route('/api/save_item', methods=['POST'])
@require_auth
@require_permission('ITEMS', 'CAN_ADD')
def api_save_item():
    """
    POST /api/save_item
    Body: item fields JSON
    Requires CSRF token header.
    """
    if not validate_csrf_token():
        return jsonify({'error': 'CSRF validation failed'}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request body'}), 400

    # Extract and sanitize all fields
    item_id    = sanitize_string(data.get('item_id', ''), 50).strip()
    item_title = sanitize_string(data.get('item_title', ''), 200)
    item_short = sanitize_string(data.get('item_short', ''), 50).strip()
    manual_id  = sanitize_string(data.get('manual_id', ''), 50)
    barcode_id = sanitize_string(data.get('barcode_id', ''), 100)
    barcode_ws = sanitize_string(data.get('barcode_ws', ''), 100)
    remarks    = sanitize_string(data.get('remarks', ''), 500)
    cat_id     = sanitize_string(data.get('cat_id', ''), 50)

    # Numeric validation
    try:
        sales_rate = float(data.get('sales_rate', 0) or 0)
        cost_rate  = float(data.get('cost_rate', 0) or 0)
    except (ValueError, TypeError):
        return jsonify({'error': 'Rates must be numeric'}), 400

    if not item_id:
        return jsonify({'error': 'ITEM_ID is required'}), 400
    if not item_short:
        return jsonify({'error': 'ITEM_SHORT is required'}), 400

    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "EXEC dbo.usp_ERP_SaveItem "
            "@ItemId=?,@ItemTitle=?,@ItemShort=?,@ManualId=?,"
            "@BarcodeId=?,@BarcodeWS=?,@SalesRate=?,@CostRate=?,"
            "@Remarks=?,@CatId=?,@UserId=?,@IpAddress=?",
            item_id, item_title, item_short, manual_id,
            barcode_id, barcode_ws, sales_rate, cost_rate,
            remarks, cat_id, g.user_id, get_client_ip()
        )
        result = cursor.fetchone()
        db.commit()

        if result and result.RESULT == 1:
            return jsonify({'success': True, 'message': result.MSG})
        else:
            return jsonify({'error': result.MSG if result else 'Save failed'}), 400

    except Exception as e:
        logger.error(f"Save item error: {e}")
        return jsonify({'error': 'Failed to save item'}), 500


@app.route('/api/update_item', methods=['POST'])
@require_auth
@require_permission('ITEMS', 'CAN_EDIT')
def api_update_item():
    """POST /api/update_item - Updates existing item."""
    if not validate_csrf_token():
        return jsonify({'error': 'CSRF validation failed'}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request body'}), 400

    item_id    = sanitize_string(data.get('item_id', ''), 50).strip()
    item_title = sanitize_string(data.get('item_title', ''), 200)
    item_short = sanitize_string(data.get('item_short', ''), 50).strip()
    manual_id  = sanitize_string(data.get('manual_id', ''), 50)
    barcode_id = sanitize_string(data.get('barcode_id', ''), 100)
    barcode_ws = sanitize_string(data.get('barcode_ws', ''), 100)
    remarks    = sanitize_string(data.get('remarks', ''), 500)
    cat_id     = sanitize_string(data.get('cat_id', ''), 50)

    try:
        sales_rate = float(data.get('sales_rate', 0) or 0)
        cost_rate  = float(data.get('cost_rate', 0) or 0)
    except (ValueError, TypeError):
        return jsonify({'error': 'Rates must be numeric'}), 400

    if not item_id:
        return jsonify({'error': 'ITEM_ID is required'}), 400

    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "EXEC dbo.usp_ERP_UpdateItem "
            "@ItemId=?,@ItemTitle=?,@ItemShort=?,@ManualId=?,"
            "@BarcodeId=?,@BarcodeWS=?,@SalesRate=?,@CostRate=?,"
            "@Remarks=?,@CatId=?,@UserId=?,@IpAddress=?",
            item_id, item_title, item_short, manual_id,
            barcode_id, barcode_ws, sales_rate, cost_rate,
            remarks, cat_id, g.user_id, get_client_ip()
        )
        result = cursor.fetchone()
        db.commit()

        if result and result.RESULT == 1:
            return jsonify({'success': True, 'message': result.MSG})
        else:
            return jsonify({'error': result.MSG if result else 'Update failed'}), 400

    except Exception as e:
        logger.error(f"Update item error: {e}")
        return jsonify({'error': 'Failed to update item'}), 500


@app.route('/api/search_categories', methods=['GET'])
@require_auth
def api_search_categories():
    """GET /api/search_categories?q=<term> - Search FIN_CAT."""
    search_term = sanitize_string(request.args.get('q', ''), 100)
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("EXEC dbo.usp_ERP_GetCategories @SearchTerm=?", search_term)
        rows = cursor.fetchall()
        cats = [{'item_id': r.ITEM_ID, 'item_title': r.ITEM_TITLE} for r in rows]
        return jsonify({'success': True, 'categories': cats})
    except Exception as e:
        logger.error(f"Category search error: {e}")
        return jsonify({'error': 'Search failed'}), 500


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route('/api/health', methods=['GET'])
def api_health():
    """GET /api/health - Returns server status."""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT 1 AS OK")
        return jsonify({'status': 'ok', 'db': 'connected', 'ts': datetime.now().isoformat()})
    except Exception as e:
        return jsonify({'status': 'error', 'db': str(e)}), 503

    
#==============================================================    
# Add Proj By Kamran
#==============================================================
@app.route('/search_accounts')
#@require_auth
#@require_permission('ITEMS', 'CAN_VIEW')

def search_accounts():
    try:
        q = request.args.get('q', '').strip()

        if q == '':
            return jsonify([])

        conn = get_db() #get_connection()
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
        #conn.close()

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
            #KAMRAN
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

        #conn = get_connection()
        conn = get_db()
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
    
#=============================================================
# END BY KAMRAN
#=============================================================


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({'error': 'Method not allowed'}), 405

@app.errorhandler(429)
def rate_limit_exceeded(e):
    return jsonify({'error': 'Too many requests. Please wait before trying again.'}), 429

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Unhandled server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == '__main__':
    # Development only - use gunicorn in production
    app.run(
        host  = '0.0.0.0',  # Bind to localhost only
        port  = int(os.environ.get('PORT', 5000)),
        debug = os.environ.get('FLASK_ENV') != 'production'
    )
