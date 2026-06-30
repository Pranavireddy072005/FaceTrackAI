import sqlite3

connection = sqlite3.connect("database/attendance.db")
cursor = connection.cursor()

# ---------------- Students Table ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    roll TEXT,
    email TEXT,
    department TEXT
)
""")

# ---------------- Attendance Table ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    name TEXT,
    roll TEXT,
    date TEXT,
    time TEXT,
    status TEXT
)
""")

connection.commit()
connection.close()

print("Database Created Successfully!")

