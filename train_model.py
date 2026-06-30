import cv2
import os
import numpy as np

# Create recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()

dataset_path = "dataset"

faces = []
labels = []

label_map = {}
current_label = 0

# Read dataset
for roll in os.listdir(dataset_path):

    student_folder = os.path.join(dataset_path, roll)

    if not os.path.isdir(student_folder):
        continue

    # Assign numeric label
    if roll not in label_map:
        label_map[roll] = current_label
        current_label += 1

    label = label_map[roll]

    for image in os.listdir(student_folder):

        image_path = os.path.join(student_folder, image)

        face = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        if face is None:
            continue

        faces.append(face)
        labels.append(label)

labels = np.array(labels, dtype=np.int32)

print("Images :", len(faces))
print("Labels :", len(labels))
print("Training...")
print(type(faces))
print(type(faces[0]))
print(repr(faces[0]))

recognizer.train(faces, labels)

os.makedirs("trainer", exist_ok=True)

recognizer.save("trainer/trainer.yml")

print("✅ Training Completed Successfully!")