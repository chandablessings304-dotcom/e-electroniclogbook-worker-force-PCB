import sqlite3
conn = sqlite3.connect('e_logbook.db')
c = conn.cursor()
c.execute("""CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT,
    role TEXT,
    full_name TEXT,
    email TEXT,
    marital_status TEXT,
    nrc TEXT,
    license TEXT,
    place_of_work TEXT,
    ministry TEXT           
)""")
c.execute("""CREATE TABLE logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    timestamp TEXT,
    lat REAL,
    lng REAL,
    note TEXT,
    position TEXT      
)""")

c.execute('''CREATE TABLE IF NOT EXISTS leave_requests (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  type TEXT,
  start_date TEXT,
  end_date TEXT,
  reason TEXT,
  status TEXT DEFAULT 'pending',
  rejection_reason TEXT,        
  FOREIGN KEY(user_id) REFERENCES users(id)
)''')
c.execute("""CREATE TABLE worker_locations (
    user_id INTEGER,
    lat REAL,
    lng REAL,
    last_seen TEXT
)""")
c.execute("""CREATE TABLE notifications (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    message TEXT,
    read_status INTEGER,
    timestamp TEXT
)""")
c.execute("""CREATE TABLE uploads (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    type TEXT,
    filepath TEXT,
    upload_date TEXT
)""")

conn.commit()
conn.close()
