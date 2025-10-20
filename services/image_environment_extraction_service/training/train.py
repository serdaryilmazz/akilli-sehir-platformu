import torch
import torch.nn as nn
import torch.optim as optim
from model.architecture import build_haze_classifier_model

print("Hava durumu model eğitim süreci başlıyor (simülasyon)...")
model = build_haze_classifier_model()

# Varsayımsal Veri Yükleyici
dummy_images = torch.randn(15, 3, 224, 224)
# 0: Net, 1: Orta Puslu, 2: Yoğun Puslu
dummy_labels = torch.randint(0, 3, (15,))

# Kayıp fonksiyonu (Sınıflandırma için Cross-Entropy)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

num_epochs = 5
for epoch in range(num_epochs):
    model.train()
    optimizer.zero_grad()
    outputs = model(dummy_images)
    loss = criterion(outputs, dummy_labels)
    loss.backward()
    optimizer.step()
    print(f'Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.4f}')

torch.save(model.state_dict(), 'trained_haze_model.pth')
print("Model eğitimi tamamlandı ve 'trained_haze_model.pth' olarak kaydedildi.")