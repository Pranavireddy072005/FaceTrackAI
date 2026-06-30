import cv2
import os
import sqlite3
import numpy as np

dataset_path = "dataset"

faces = []
ids = []

# Connect to database
conn = sqlite3.connect("database/attendance.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("Loading dataset...")

for roll in os.listdir(dataset_path):

    student_folder = os.path.join(dataset_path, roll)

    if not os.path.isdir(student_folder):
        continue

    # Find student's database ID using roll number
    student = cursor.execute(
        "SELECT id FROM students WHERE roll=?",
        (roll,)
    ).fetchone()

    if student is None:
        print("Student not found:", roll)
        continue

    student_id = student["id"]

    print(f"Processing {roll} -> ID {student_id}")

    for image_name in os.listdir(student_folder):

        image_path = os.path.join(student_folder, image_name)

        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            continue

        faces.append(image)
        ids.append(student_id)

print("Total Images:", len(faces))

recognizer = cv2.face.LBPHFaceRecognizer_create()

recognizer.train(faces, np.array(ids))

os.makedirs("trainer", exist_ok=True)
recognizer.save("trainer/trainer.yml")

conn.close()

print("Training Completed Successfully!")