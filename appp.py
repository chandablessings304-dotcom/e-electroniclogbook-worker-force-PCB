from flask import Flask, render_template, request, jsonify, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret123'

# Clock endpoint
@app.route('/clock', methods=['POST'])
def clock():
    data = request.get_json()
    action = data['action']
    username = session.get('username')
    now = datetime.now()

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    if action == 'in':
        c.execute("INSERT INTO attendance (username, clock_in, status) VALUES (?, ?, ?)", 
                  (username, now, 'Active'))
        message = f"{username} clocked in at {now.strftime('%H:%M:%S')}"
    elif action == 'out':
        c.execute("SELECT clock_in FROM attendance WHERE username=? AND clock_out IS NULL", (username,))
        row = c.fetchone()
        if row:
            clock_in_time = datetime.fromisoformat(row[0])
            hours_worked = round((now - clock_in_time).total_seconds() / 3600, 2)
            c.execute("UPDATE attendance SET clock_out=?, hours_worked=?, status=? WHERE username=? AND clock_out IS NULL", 
                      (now, hours_worked, 'Inactive', username))
            message = f"{username} clocked out. Hours worked today: {hours_worked}"
        else:
            message = "You have not clocked in today."
    conn.commit()
    conn.close()

    return jsonify({'message': message})

# Worker status endpoint
@app.route('/worker-status')
def worker_status():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT username, status, IFNULL(hours_worked, 0) FROM attendance WHERE date(clock_in) = date('now')")
    workers = [{'name': row[0], 'status': row[1], 'hours_today': row[2]} for row in c.fetchall()]
    conn.close()
    return jsonify(workers)
