from flask import Flask, render_template, request
from datetime import date
import sqlite3

app = Flask(__name__)

DATABASE = "attendance.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database and add 50 students
import sqlite3

def get_db():
    conn = sqlite3.connect("attendance.db")
    conn.row_factory = sqlite3.Row
    return conn
    
def create_tables():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll TEXT NOT NULL,
            status TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (roll) REFERENCES students(roll),
            UNIQUE (roll, date)
        )
    """)

    students_data = [
        (1, "Aarav"),
        (2, "Aditi"),
        (3, "Aisha"),
        (4, "Akash"),
        (5, "Alina"),
        (6, "Aman"),
        (7, "Ananya"),
        (8, "Arjun"),
        (9, "Aisha"),
        (10, "Ayush"),
        (11, "Bhavana"),
        (12, "Chitra"),
        (13, "Daniel"),
        (14, "Dev"),
        (15, "Divya"),
        (16, "Emma"),
        (17, "Farhan"),
        (18, "Gauri"),
        (19, "Harsh"),
        (20, "Ishita"),
        (21, "John"),
        (22, "Kabir"),
        (23, "Kiran"),
        (24, "Lakshmi"),
        (25, "Manisha"),
        (26, "Meera"),
        (27, "Naina"),
        (28, "Neha"),
        (29, "Nikhil"),
        (30, "Nithin"),
        (31, "Olivia"),
        (32, "Ovin"),
        (33, "Pooja"),
        (34, "Priya"),
        (35, "Priyanka"),
        (36, "Rahul"),
        (37, "Riya"),
        (38, "Rohan"),
        (39, "Sameer"),
        (40, "Sara"),
        (41, "Shreya"),
        (42, "Sneha"),
        (43, "Sonia"),
        (44, "Thara"),
        (45, "Uma"),
        (46, "Varun"),
        (47, "Vikram"),
        (48, "Yash"),
        (49, "Zara"),
        (50, "Zoya")
    ]

    conn.executemany(
        "INSERT OR IGNORE INTO students (roll, name) VALUES (?, ?)",
        [(str(roll), name) for roll, name in students_data]
    )

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    conn = get_db()

    students = conn.execute(
        "SELECT * FROM students ORDER BY CAST(roll AS INTEGER)"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=[dict(s) for s in students]
    )


# Add student
@app.route("/add_student", methods=["POST"])
def add_student():
    name = request.form["name"]
    roll = request.form["roll"]

    conn = get_db()

    try:
        conn.execute(
            "INSERT INTO students (name, roll) VALUES (?, ?)",
            (name, roll)
        )
        conn.commit()
        message = "Student Added Successfully!"

    except sqlite3.IntegrityError:
        message = "Roll Number Already Exists!"

    conn.close()
    return message


# Mark attendance
@app.route("/attendance", methods=["POST"])
def mark_attendance():
    roll = request.form["roll"]
    status = request.form["status"]
    today = date.today().isoformat()

    conn = get_db()

    student = conn.execute(
        "SELECT roll FROM students WHERE roll = ?",
        (roll,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student Roll Number Not Found!"

    try:
        conn.execute(
            """INSERT INTO attendance (roll, status, date)
               VALUES (?, ?, ?)""",
            (roll, status, today)
        )
        conn.commit()
        message = "Attendance Saved Successfully!"

    except sqlite3.IntegrityError:
        message = "Attendance Already Marked Today!"

    conn.close()
    return message

# Student Dashboard
@app.route("/student_dashboard", methods=["POST"])
def student_dashboard():
    roll = request.form["roll"]

    conn = get_db()

    student = conn.execute(
        "SELECT * FROM students WHERE roll = ?",
        (roll,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student Roll Number Not Found!"

    attendance = conn.execute(
        "SELECT * FROM attendance WHERE roll = ? ORDER BY date DESC",
        (roll,)
    ).fetchall()

    total = len(attendance)
    present = sum(1 for a in attendance if a["status"] == "Present")
    absent = sum(1 for a in attendance if a["status"] == "Absent")

    conn.close()

    return render_template(
        "student_dashboard.html",
        student=dict(student),
        attendance=[dict(a) for a in attendance],
        total=total,
        present=present,
        absent=absent
    )
# Attendance report
@app.route("/report")
def report():
    conn = get_db()

    attendance = conn.execute(
        "SELECT * FROM attendance ORDER BY date DESC"
    ).fetchall()

    students = conn.execute(
        "SELECT * FROM students ORDER BY CAST(roll AS INTEGER)"
    ).fetchall()

    conn.close()

    return render_template(
        "report.html",
        attendance=[dict(a) for a in attendance],
        students=[dict(s) for s in students]
    )


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)