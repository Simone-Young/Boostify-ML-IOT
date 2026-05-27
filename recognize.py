import face_recognition
import cv2
import pickle
import numpy as np

# Load encodings
print("🔄 Loading encodings...")
with open("encodings.pkl", "rb") as f:
    data = pickle.load(f)

known_encodings = data["encodings"]
known_names = data["names"]
print(f"✅ {len(known_encodings)} encoding loaded!")

# Buka kamera
cap = cv2.VideoCapture(0)

# Variabel untuk optimasi
face_locations = []
face_encodings = []
face_names = []
process_this_frame = True  # proses selang-seling

print("🎥 Kamera aktif! Tekan Q untuk berhenti.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Hanya proses setiap 2 frame sekali
    if process_this_frame:
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small, model="hog")
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
            name = "Unknown"

            if True in matches:
                face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                best_match = np.argmin(face_distances)
                if matches[best_match]:
                    name = known_names[best_match]

            face_names.append(name)

    process_this_frame = not process_this_frame  # toggle

    # Gambar hasil di frame asli
    for (top, right, bottom, left), name in zip(face_locations, face_names):
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        cv2.putText(frame, name, (left + 6, bottom - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("Boostify - Face Recognition", frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()