
from flask import Flask, render_template, request, redirect, url_for, session,jsonify,Response
import sqlite3
from datetime import datetime

import pandas as pd



app = Flask(__name__)
app.secret_key = 'your_secret_key'

def get_db_connection():
    conn = sqlite3.connect('e_logbook.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Dummy login logic (replace with hashed passwords and validation)
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username =  request.form["username"]
        password = request.form["password"]
        full_name = request.form["full_name"]
        email = request.form["email"]
        role = request.form["role"]
        marital_status = request.form["maritial_status"]
        nrc = request.form["nrc"]
        license=request.form["license"]
        place_of_work = request.form["place_of_work"]
        ministry = request.form["ministry"]
        DB_PATH = 'e_logbook.db'
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (username ,password ,role  ,full_name  ,email  ,marital_status  ,nrc  ,license  ,place_of_work  ,ministry)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (username ,password ,role  ,full_name  ,email  ,marital_status  ,nrc  ,license  ,place_of_work  ,ministry ))
            conn.commit()
            print(f"✅ Admin '{username}' added successfully.")
        except sqlite3.IntegrityError as e:
            print(f"❌ Error: {e}")
        finally:
            conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard', )
def dashboard():
    if 'role' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')


@app.route('/clock', methods=['GET', 'POST'])
def clock():
    if 'user_id' not in session:
        if request.method == 'POST':
            return jsonify({'message': 'Not logged in'}), 401
        return redirect('/login')

    if request.method == 'GET':
        return render_template('clock.html')

    elif request.method == 'POST':
        data = request.get_json()
        action = data.get('action')
        lat = data.get('lat')
        lng = data.get('lng')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        if action not in ['in', 'out','in by visitor','Not Coming to Work','Logging in Late','Logging out Early','Leaving Workplace Early']:
            return jsonify({'message': 'Invalid action.'})

        conn = sqlite3.connect('e_logbook.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO logs (user_id, timestamp, lat, lng, note)
            VALUES (?, ?, ?, ?, ?)
        """, (session['user_id'], timestamp, lat, lng, f'Clock {action}'))
        conn.commit()
        conn.close()

        return jsonify({'message': f'Clock {action} recorded at {timestamp}.'})


@app.route('/view_logs')
def view_logs():
    if 'user_id' not in session or session['role'] != 'admin':
        return "Unauthorized", 403

    conn = sqlite3.connect('e_logbook.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT logs.id, users.full_name, logs.timestamp, logs.note, logs.lat, logs.lng
        FROM logs
        JOIN users ON logs.user_id = users.id
        ORDER BY logs.timestamp DESC
    """)
    records = cursor.fetchall()
    conn.close()

    return render_template('view_logs.html', records=records)

@app.route('/leave-request', methods=['GET', 'POST'])
def leave_request():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        leave_type = request.form['type']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        reason = request.form['reason']
        user_id = session['user_id']

        conn = sqlite3.connect('e_logbook.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO leave_requests (user_id, type, start_date, end_date, reason, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, leave_type, start_date, end_date, reason, 'pending'))
        conn.commit()
        conn.close()

        return "Leave request submitted!"

    return render_template('leave_request.html')
@app.route('/leave-requests')
def view_leave_requests():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/login')

    conn = sqlite3.connect('e_logbook.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT leave_requests.id, users.full_name, leave_requests.type, start_date, end_date, reason, status
        FROM leave_requests
        JOIN users ON leave_requests.user_id = users.id
        ORDER BY leave_requests.id DESC
    """)
    requests = cursor.fetchall()
    conn.close()

    return render_template('leave_list.html', requests=requests)
@app.route('/approve-leave/<int:id>')
def approve_leave(id):
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/login')

    conn = sqlite3.connect('e_logbook.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE leave_requests SET status='approved' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/leave-requests')

from flask import request

@app.route('/reject-leave/<int:id>', methods=['GET', 'POST'])
def reject_leave(id):
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/login')

    if request.method == 'POST':
        reason = request.form.get('rejection_reason', '').strip()

        conn = sqlite3.connect('e_logbook.db')
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE leave_requests
            SET status='rejected', rejection_reason=?
            WHERE id=?
        """, (reason, id))
        conn.commit()
        conn.close()
        return redirect('/leave-requests')

    # GET request: show form to enter rejection reason
    return render_template('reject_leave.html', leave_id=id)

@app.route('/my-leaves')
def my_leaves():
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('e_logbook.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT type, start_date, end_date, reason, status,rejection_reason
        FROM leave_requests
        WHERE user_id=?
        ORDER BY id DESC
    """, (session['user_id'],))
    leaves = cursor.fetchall()
    conn.close()

    return render_template('my_leaves.html', leaves=leaves)


@app.route('/export_logs_csv')
def export_logs_csv():
    if 'user_id' not in session or session.get('role') != 'admin':
        return "Unauthorized", 403

    conn = sqlite3.connect('e_logbook.db')
    query = """
        SELECT logs.id, users.full_name, logs.timestamp, logs.note, logs.lat, logs.lng
        FROM logs
        JOIN users ON logs.user_id = users.id
        ORDER BY logs.timestamp DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    csv_data = df.to_csv(index=False)
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=logs_export.csv'}
    )


@app.route('/export_leaves_csv')
def export_leaves_csv():
    if 'user_id' not in session or session.get('role') != 'admin':
        return "Unauthorized", 403

    conn = sqlite3.connect('e_logbook.db')
    query = """
        SELECT leave_requests.id, users.full_name, leave_requests.type, leave_requests.start_date,
               leave_requests.end_date, leave_requests.reason, leave_requests.status
        FROM leave_requests
        JOIN users ON leave_requests.user_id = users.id
        ORDER BY leave_requests.id DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    csv_data = df.to_csv(index=False)
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=leaves_export.csv'}
    )


@app.route('/admin_panel')
def admin_panel():
    return render_template('admin_panel.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/export_logs')
def export_logs():
    return render_template('export_logs.html')

@app.route('/logout',methods=['GET','POST'])
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
