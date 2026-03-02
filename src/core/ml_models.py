import torch
from facenet_pytorch import MTCNN, InceptionResnetV1

device = torch.device('cpu')
mtcnn_single = MTCNN(keep_all=False, device=device)
mtcnn_multi = MTCNN(keep_all=True, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)