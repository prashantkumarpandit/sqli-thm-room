import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "super_secret_session_encryption_key_2026_admin_portal!!!"

# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'login_lab.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop table if exists to start fresh
    cursor.execute("DROP TABLE IF EXISTS users")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            email TEXT,
            full_name TEXT,
            role TEXT,
            last_login TEXT
        )
    """)
    
    # Dummy Users
    users = [
        # Administrator account (highly secure complex password to prevent brute force / guessing)
        ("administrator", "AdminSecureGateKey_2026_XYZ!9875", "admin@cyber-corp.com", "Chief System Administrator", "admin", "2026-05-21 14:22:18"),
        
        # Standard Staff account (simple password for easy testing)
        ("staff_member", "staff123", "staff_audit@cyber-corp.com", "Junior Staff Auditor", "staff", "2026-05-20 18:04:12"),
        
        # Additional staff members to populate user lists
        ("developer_team", "devPassCorp123", "dev@cyber-corp.com", "Lead Portal Developer", "developer", "2026-05-21 09:12:45")
    ]
    
    cursor.executemany("""
        INSERT INTO users (username, password, email, full_name, role, last_login)
        VALUES (?, ?, ?, ?, ?, ?)
    """, users)
    
    conn.commit()
    conn.close()

# Initialize DB on startup
init_db()

@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))
        
    error = None
    query_executed = ""
    db_logs = "Connection Opened...\n"
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # ⚠️ VULNERABILITY POINT: String Concatenation!
        query_executed = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        db_logs += f"Constructing authentication check...\n"
        db_logs += f"Query ready for execution.\n"
        
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            db_logs += f"Executing Query: {query_executed}\n"
            cursor.execute(query_executed)
            user_row = cursor.fetchone()
            
            if user_row:
                user_data = dict(user_row)
                db_logs += f"Record Found! Username matched: {user_data['username']} (Role: {user_data['role']})\n"
                db_logs += "Establishing session... Authentication Successful.\n"
                conn.close()
                
                # Session variables set
                session['username'] = user_data['username']
                session['full_name'] = user_data['full_name']
                session['role'] = user_data['role']
                session['email'] = user_data['email']
                session['last_login'] = user_data['last_login']
                
                return redirect(url_for('dashboard'))
            else:
                db_logs += "Database returned: No match found. Access Denied.\n"
                error = "Invalid credentials. Please verify your administrative username and password."
                conn.close()
        except sqlite3.Error as e:
            error = str(e)
            db_logs += f"⚠️ SQLITE SYNTAX EXCEPTION: {error}\n"
            db_logs += "Transaction aborted.\n"
            
    return render_template(
        'login.html',
        error=error,
        query=query_executed,
        db_logs=db_logs
    )

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
        
    # Check if the user bypassed as 'administrator'
    solved = (session['username'] == 'administrator')
    
    # Audit log mock data for realistic interface
    audit_logs = [
        {"time": "19:24:12", "action": "Database status checked", "ip": "127.0.0.1", "status": "Success"},
        {"time": "19:12:45", "action": "Staff Developer logged in", "ip": "192.168.1.45", "status": "Success"},
        {"time": "18:04:12", "action": "Auditor modified post index", "ip": "192.168.1.18", "status": "Success"},
        {"time": "17:33:01", "action": "Backup initialized", "ip": "127.0.0.1", "status": "Scheduled"}
    ]
    
    # User lists mock data
    active_users = [
        {"name": "Chief Administrator", "user": "administrator", "status": "ONLINE", "color": "#10b981"},
        {"name": "Junior Auditor", "user": "staff_member", "status": "OFFLINE", "color": "#6b7280"},
        {"name": "Lead Developer", "user": "developer_team", "status": "OFFLINE", "color": "#6b7280"}
    ]
    
    return render_template(
        'dashboard.html',
        username=session['username'],
        full_name=session['full_name'],
        role=session['role'],
        email=session['email'],
        last_login=session['last_login'],
        audit_logs=audit_logs,
        active_users=active_users,
        solved=solved
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/reset')
def reset():
    init_db()
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
