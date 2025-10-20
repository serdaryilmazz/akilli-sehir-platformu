import torch.nn as nn
from torchvision import models

def build_haze_classifier_model():
    """
    Önceden eğitilmiş bir ResNet18 modelini pusluluk sınıflandırması için uyarlar.
    Model, 3 sınıf döndürecek: (Net, Orta Puslu, Yoğun Puslu)
    """
    model = models.resnet18(pretrained=True)
    num_ftrs = model.fc.in_features
    # Son katmanı 3 sınıf için değiştiriyoruz
    model.fc = nn.Linear(num_ftrs, 3) 
    return model