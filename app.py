from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    make_response,
    send_file
)

import sqlite3
import cv2
import os
import csv
import io
import subprocess

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle
)

from reportlab.lib import colors
app = Flask(__name__)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Temporary (We'll connect SQLite later)
        print("Username:", username)
        print("Password:", password)

    return render_template("login.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        email = request.form["email"]
        department = request.form["department"]

        conn = sqlite3.connect("database/attendance.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students(name, roll, email, department)
            VALUES (?, ?, ?, ?)
        """, (name, roll, email, department))

        conn.commit()
        conn.close()

        return """
        <script>
        alert("Student Registered Successfully!");
        window.location="/register";
        </script>
        """

    return render_template("register.html")

# ---------------- DASHBOARD ----------------
from datetime import date

@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Today's date
    today = date.today().strftime("%Y-%m-%d")

    # Present today
    cursor.execute("""
        SELECT COUNT(DISTINCT student_id)
        FROM attendance
        WHERE date=?
    """, (today,))

    present = cursor.fetchone()[0]

    absent = total_students - present

    if total_students == 0:
        percentage = 0
    else:
        percentage = round((present / total_students) * 100, 2)

    conn.close()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        present=present,
        absent=absent,
        attendance=percentage
    )

# ---------------- STUDENTS ----------------
@app.route("/students")
def students():

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    conn.close()

    return render_template("students.html", students=students)



@app.route("/edit_student/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        email = request.form["email"]
        department = request.form["department"]

        cursor.execute("""
            UPDATE students
            SET name=?, roll=?, email=?, department=?
            WHERE id=?
        """, (name, roll, email, department, id))

        conn.commit()
        conn.close()

        return redirect("/students")

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template("edit_student.html", student=student)

@app.route("/delete_student/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("database/attendance.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/students")
# ---------------- ATTENDANCE ----------------
@app.route("/attendance")
def attendance():
    return render_template("attendance.html")


# ---------------- REPORTS ----------------
@app.route("/reports")
def reports():

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM attendance
        ORDER BY date DESC, time DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "reports.html",
        records=records
    )
# ---------------- CAPTURE FACE ----------------
@app.route("/capture_face/<roll>")
def capture_face(roll):

    dataset_path = os.path.join("dataset", roll)

    if not os.path.exists(dataset_path):
        os.makedirs(dataset_path)

    face_detector = cv2.CascadeClassifier(
        "models/haarcascade_frontalface_default.xml"
    )

    camera = cv2.VideoCapture(0)


    count = 0

    while True:

        ret, frame = camera.read()
        

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5
        )
        

        for (x, y, w, h) in faces:

            count += 1

            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            cv2.imwrite(
                os.path.join(dataset_path, f"{count}.jpg"),
                face
            )

            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                str(count),
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

        if count >= 100:
            break

    
    camera.release()

    return redirect("/students")






@app.route("/start_attendance")
def start_attendance():

    subprocess.run(["python", "recognize_faces.py"])

    return redirect("/reports")



@app.route("/export_csv")
def export_csv():

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM attendance
        ORDER BY date DESC, time DESC
    """)

    records = cursor.fetchall()
    conn.close()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Student ID",
        "Name",
        "Roll No",
        "Date",
        "Time",
        "Status"
    ])

    for row in records:

        writer.writerow([
            row["student_id"],
            row["name"],
            row["roll"],
            row["date"],
            row["time"],
            row["status"]
        ])

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = \
        "attachment; filename=attendance_report.csv"

    response.headers["Content-type"] = "text/csv"

    return response

@app.route("/export_pdf")
def export_pdf():

    conn = sqlite3.connect("database/attendance.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id, name, roll, date, time, status
        FROM attendance
        ORDER BY date DESC, time DESC
    """)

    records = cursor.fetchall()
    conn.close()

    pdf_file = "attendance_report.pdf"

    document = SimpleDocTemplate(pdf_file)

    data = [[
        "Student ID",
        "Name",
        "Roll No",
        "Date",
        "Time",
        "Status"
    ]]

    for row in records:

        data.append([
            row["student_id"],
            row["name"],
            row["roll"],
            row["date"],
            row["time"],
            row["status"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.blue),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),1,colors.black),
        ("BACKGROUND",(0,1),(-1,-1),colors.beige),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("BOTTOMPADDING",(0,0),(-1,0),10)
    ]))

    document.build([table])

    return send_file(
        pdf_file,
        as_attachment=True
    )

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
