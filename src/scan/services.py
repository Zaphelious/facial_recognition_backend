import cv2
import numpy as np
import time
from deepface import DeepFace
from sqlalchemy import false

def generate_embeddings(image: np.ndarray):

    try:

        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        embeddings = DeepFace.represent(
            img_path=rgb_image,
            model_name='ArcFace',
            enforce_detection=False
        )

        if embeddings and len(embeddings) > 0:
            return embeddings[0]['embedding']

    except Exception as e:
        print(f'Error generating embeddings: {e}')
        return None


def detect_faces():
    is_scanning = false
    scan_complete = false
    first_sight = None

    cap = cv2.VideoCapture(0)

    classifier_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(classifier_path)

    try:

        while True:

            ret, frame = cap.read()

            if not ret: break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
            )

            if len(faces) > 0:

                (x, y, w, h) = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)[0]

                if not is_scanning and not scan_complete:
                    first_sight = time.time()
                    is_scanning = True

            color = (0, 255, 0) if scan_complete else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 1)

            if is_scanning and not scan_complete:
                elapsed = time.time() - first_sight

                if elapsed > 4:
                    face_crop = frame[y:y + h, x:x + w]
                    embeddings = generate_embeddings(face_crop)

                    scan_complete = True
                    is_scanning = False

    except KeyboardInterrupt:
        pass
