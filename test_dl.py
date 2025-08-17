import face_recognition
import cv2
import numpy as np
import os
import csv
import time
from datetime import datetime
from win32com.client import Dispatch

def speak(text):
    engine = Dispatch("SAPI.SpVoice")
    engine.Speak(text)

# Load known faces
known_face_encodings = []
known_face_names = []

for file in os.listdir("known_faces"):
    if file.endswith(".jpg") or file.endswith(".png"):
        img = face_recognition.load_image_file(f"known_faces/{file}")
        enc = face_recognition.face_encodings(img)
        if enc:
            known_face_encodings.append(enc[0])
            known_face_names.append(os.path.splitext(file)[0])

# Start camera
video = cv2.VideoCapture(0)
marked = False

while True:
    ret, frame = video.read()
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb_small)
    encodings = face_recognition.face_encodings(rgb_small, faces)

    for face_encoding, face_location in zip(encodings, faces):
        matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
        name = "Unknown"

        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
        best_match_index = np.argmin(face_distances)

        if matches[best_match_index]:
            name = known_face_names[best_match_index]

        top, right, bottom, left = [v * 4 for v in face_location]
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        if name != "Unknown" and not marked:
            ts = time.time()
            date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
            timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
            attendance = [name, timestamp]
            file_path = f"attendance/Attendance_{date}.csv"
            file_exists = os.path.isfile(file_path)

            with open(file_path, "+a", newline="") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["Name", "Time"])
                writer.writerow(attendance)

            speak("Attendance Taken")
            print("✅ Attendance marked for", name)
            marked = True
            time.sleep(2)
            speak("Goodbye")
            video.release()
            cv2.destroyAllWindows()
            exit()

    cv2.imshow("Face Recognition Attendance", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        speak("Goodbye")
        break

video.release()
cv2.destroyAllWindows()
