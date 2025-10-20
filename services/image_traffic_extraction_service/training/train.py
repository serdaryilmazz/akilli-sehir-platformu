import torch
import torch.nn as nn
import torch.optim as optim
from model.architecture import build_vehicle_counter_model
# Gerçek bir senaryoda, UA-DETRAC gibi bir veri setini yükleyecek bir DataLoader olurdu.
# Bu script, sürecin mantığını göstermektedir.

print("Model eğitim süreci başlıyor (simülasyon)...")

# Modeli oluştur
model = build_vehicle_counter_model()

# Varsayımsal Veri Yükleyici (Gerçekte bu, diskten görüntüleri okur)
# 10 sahte görüntü ve etiket (araç sayısı) oluşturalım
dummy_images = torch.randn(10, 3, 224, 224) # 10 adet 224x224 RGB görüntü
dummy_labels = torch.randint(5, 50, (10, 1)).float() # 5 ile 50 arasında rastgele araç sayıları

# Kayıp fonksiyonu (Loss Function) ve Optimizer
# Regresyon problemi olduğu için Mean Squared Error (MSE) kullanıyoruz.
criterion = nn.MSELoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

# Eğitim döngüsü
num_epochs = 5
for epoch in range(num_epochs):
    model.train() # Modeli eğitim moduna al

    # Optimizer'ın gradient'lerini sıfırla
    optimizer.zero_grad()

    # İleri yayılım (Forward pass)
    outputs = model(dummy_images)

    # Kaybı hesapla
    loss = criterion(outputs, dummy_labels)

    # Geri yayılım (Backward pass) ve optimizasyon
    loss.backward()
    optimizer.step()

    print(f'Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.4f}')

# Eğitim tamamlandıktan sonra modeli kaydet
# Bu dosya, app.py tarafından tahminleme için kullanılacak.
torch.save(model.state_dict(), 'trained_vehicle_model.pth')
print("Model eğitimi tamamlandı ve 'trained_vehicle_model.pth' olarak kaydedildi.")