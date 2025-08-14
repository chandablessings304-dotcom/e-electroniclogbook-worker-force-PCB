import sqlite3


# === CONFIGURATION ===
DB_PATH = 'e_logbook.db'  # Path to your SQLite DB
username = 'admin'
password = 'adminpass123'
full_name = 'Admin Two'
email = 'admin2@example.com'
role = 'admin'
marital_status = "single"
nrc = "111111/12/1"
license="12345678"
place_of_work = "example"
ministry = "health"
# === HASH THE PASSWORD ===
# hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

# === CONNECT TO DATABASE AND INSERT ADMIN ===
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
