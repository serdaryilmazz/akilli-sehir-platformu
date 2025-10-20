import torch.nn as nn
from torchvision import models

def build_vehicle_counter_model():
    """
    Önceden eğitilmiş bir ResNet18 modelini araç sayımı için uyarlar.
    Model, bir görüntü alıp tek bir sayı (araç sayısı) döndürecek şekilde düzenlenir.
    """
    # Önceden eğitilmiş ResNet18 modelini yükle
    model = models.resnet18(pretrained=True)

    # Sınıflandırma katmanını (fully connected layer) değiştir
    # ResNet18'in son katmanı 512 özellik çıkarır
    num_ftrs = model.fc.in_features

    # Son katmanı, tek bir çıktı (regresyon için araç sayısı) verecek şekilde değiştiriyoruz.
    model.fc = nn.Linear(num_ftrs, 1)

    return model