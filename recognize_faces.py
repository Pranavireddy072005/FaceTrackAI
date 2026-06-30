import cv2
import sqlite3
from datetime import datetime

# ---------------- Load Recognizer ----------------
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer/trainer.yml")

# ---------------- Face Detector ----------------
face_detector = cv2.CascadeClassifier(
    "models/haarcascade_frontalface_default.xml"
)

# ---------------- Database ----------------
conn = sqlite3.connect("database/attendance.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# ---------------- Camera ----------------
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

marked = set()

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

        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200, 200))

        label, confidence = recognizer.predict(face)
        print("Label:", label, "Confidence:", confidence)

        if confidence < 65:

            student = cursor.execute(
    "SELECT id, name, roll, department FROM students WHERE id=?",
    (label,)
).fetchone()

            if student:

                name = student["name"]
                roll = student["roll"]

                today = datetime.now().strftime("%Y-%m-%d")
                now = datetime.now().strftime("%H:%M:%S")

                if label not in marked:

                    already = cursor.execute(
                        """
                        SELECT * FROM attendance
                        WHERE student_id=? AND date=?
                        """,
                        (label, today)
                    ).fetchone()

                    if already is None:

                        cursor.execute(
                            """
                            INSERT INTO attendance
                            (student_id,name,roll,date,time,status)
                            VALUES(?,?,?,?,?,?)
                            """,
                            (
                                label,
                                name,
                                roll,
                                today,
                                now,
                                "Present"
                            )
                        )

                        conn.commit()

                    marked.add(label)

                text = f"{name} ({confidence:.1f})"

            else:
                text = "Unknown"

        else:
            text = "Unknown"

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)

        cv2.putText(
            frame,
            text,
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,0),
            2
        )

    cv2.imshow("Face Recognition Attendance", frame)

    if cv2.waitKey(1) == 13:
        break

camera.release()
conn.close()
cv2.destroyAllWindows()