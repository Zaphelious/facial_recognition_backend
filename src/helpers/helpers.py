from src.core.ml_models import resnet, device, mtcnn_single, mtcnn_multi
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
import torch
import io

def decode_image(image_input: bytes | str) -> Image.Image:
    """
    Accepts raw bytes or a file path string.
    Returns a PIL RGB image.
    """
    try:
        if isinstance(image_input, str):
            return Image.open(image_input).convert("RGB")
        elif isinstance(image_input, bytes):
            return Image.open(io.BytesIO(image_input)).convert("RGB")
        else:
            raise TypeError(f"Unsupported input type: {type(image_input)}")
    except TypeError:
        raise
    except Exception as e:
        raise ValueError(f"Could not decode image: {e}")


def get_faces_tensor_single(image_input: bytes | str) -> torch.Tensor:
    """
    Detects a single face. Used for employee registration.
    """
    img = decode_image(image_input)
    tensor = mtcnn_single(img)

    if tensor is None:
        raise ValueError("No face detected in image")

    return tensor

def get_faces_tensor_multi(image_input: bytes | str) -> list[torch.Tensor]:
    """
    Detects multiple faces. Used for scan/recognition.
    """
    img = decode_image(image_input)
    tensor = mtcnn_multi(img)

    if tensor is None or len(tensor) == 0:
        raise ValueError("No faces detected in image")

    return tensor

def get_registration_embedding(image_tensor: torch.Tensor) -> list[float]:

    single_face = image_tensor.unsqueeze(0).to(device)

    with torch.no_grad():
        embedding = resnet(single_face)

    return embedding.squeeze().cpu().tolist()

def get_multiple_embeddings(image_tensor: list[torch.Tensor]) -> list[list[float]]:
    embeddings = []

    with torch.no_grad():
        for face in image_tensor:
            embedding = resnet(face.unsqueeze(0).to(device))
            embeddings.append(embedding.squeeze().cpu().tolist())

    return embeddings


def get_ph_time() -> datetime:
    return datetime.now(ZoneInfo("Asia/Manila"))