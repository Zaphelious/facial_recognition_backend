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

class FaceScanner:

    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.mode = 'attendance'
        self.cooldown = 3
        self.is_scanning = False
        self.scan_complete = False
        self.first_sight = None


    def set_mode(self, mode):
        self.mode = mode

    @staticmethod
    def register_face(self):

        classifier_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        face_cascade = cv2.CascadeClassifier(classifier_path)

        num_scan = 0

        try:

            while num_scan <= 5:

                ret, frame = self.cap.read()

                if not ret: break

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)

                if len(faces) > 0:
                    (x,y,w,h) = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[0]

                    if not self.is_scanning and not self.scan_complete:
                        self.is_scanning = True
                        self.first_sight = time.time()

                    color = (0, 255, 0) if self.scan_complete else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 1)

                    if self.is_scanning and not self.scan_complete:
                        elapsed = time.time() - self.first_sight

                        if elapsed > self.cooldown:

                            face_crop = gray[y:y + h, x:x + w]
                            embeddings = generate_embeddings(face_crop)

                            self.scan_complete = True
                            self.is_scanning = False

                            print("Embedding Done")

                else:

                    self.is_scanning = False
                    self.scan_complete = False
                    self.first_sight = None

                cv2.imshow('frame', frame)

                if cv2.waitKey(1) & 0xFF == ord('q'): break

        except KeyboardInterrupt
            pass

        self.cap.release()
        cv2.destroyAllWindows()