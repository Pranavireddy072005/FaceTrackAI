# FaceTrackAI

FaceTrackAI is a Flask-based facial recognition attendance system for colleges or training institutions. It allows administrators to register students, capture face samples, train a recognition model, mark attendance in real time, and export reports.

## Features

- Student registration with name, roll number, email, and department
- Student management pages for viewing, editing, and deleting records
- Face image capture for each student using a webcam
- Face model training from collected images
- Real-time face recognition attendance marking
- Attendance reports with CSV and PDF export
- Simple dashboard showing total students, present, absent, and attendance percentage

## Tech Stack

- Python
- Flask
- OpenCV
- NumPy
- SQLite
- ReportLab

## Project Structure

- app.py: Main Flask web application
- recognize_faces.py: Real-time face recognition attendance script
- trainer.py: Trains the face recognizer using student database IDs
- train_model.py: Alternative training script for dataset-based training
- database/database.py: Creates the SQLite database and tables
- templates/: HTML pages for the web UI
- static/: CSS, JS, and images
- dataset/: Captured face images grouped by roll number
- models/: Haar cascade face detector model
- trainer/: Trained recognizer file

## Prerequisites

- Python 3.8+
- Webcam connected to the system
- Virtual environment recommended

## Installation

1. Clone the repository
2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies

```bash
pip install flask opencv-python numpy reportlab
```

4. Initialize the database

```bash
python database/database.py
```

## Training the Model

Capture face images for each student first, then train the recognizer:

```bash
python trainer.py
```

## Running the Application

Start the web app:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000/
```

## Usage Flow

1. Open the web app
2. Register students
3. Capture face images for each student from the Students section
4. Train the face recognition model
5. Start attendance from the web interface
6. View and export attendance reports

## Notes

- The application uses SQLite, so the database file is created automatically in the database folder.
- The training process depends on having enough face images in the dataset folder for each student.
- A working camera is required for face capture and real-time attendance recognition.

## License

This project is intended for educational and demonstration purposes.
