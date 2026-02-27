from datetime import datetime
from zoneinfo import ZoneInfo
from src.employee.services import get_faces_tensor
from facenet_pytorch import MTCNN, InceptionResnetV1
import torch

device = torch.device("cpu")
mtcnn = MTCNN(keep_all=True)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

def get_ph_time():
    return datetime.now(ZoneInfo("Asia/Manila"))

def get_multiple_faces(image_input: bytes | str) -> list[list[float]]:

    faces_tensor = get_faces_tensor(image_input)

    if faces_tensor is None or len(faces_tensor) == 0:
        raise ValueError("No faces found!")

    embedding_list = []

    with torch.no_grad():

        for face in faces_tensor:
            embedding = resnet.detect(face)
            embedding_list.append(embedding)

    return embedding_list
