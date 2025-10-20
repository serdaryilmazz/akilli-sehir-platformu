# Temel imaj olarak Python'un slim versiyonunu kullanıyoruz
FROM python:3.9-slim

# Çalışma dizinini /app olarak ayarla
WORKDIR /app

# Önce requirements.txt dosyasını kopyala ve bağımlılıkları yükle
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodlarının tamamını /app dizinine kopyala
COPY . .

# Worker servisini çalıştır
CMD ["python", "app.py"]