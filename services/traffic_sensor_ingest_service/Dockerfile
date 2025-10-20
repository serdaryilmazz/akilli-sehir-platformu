# Temel imaj olarak Python'un slim versiyonunu kullanıyoruz
FROM python:3.9-slim

# Çalışma dizinini /app olarak ayarla
WORKDIR /app

# Önce requirements.txt dosyasını kopyala ve bağımlılıkları yükle
# Bu katman sadece bağımlılıklar değiştiğinde yeniden build edilir.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodlarının tamamını /app dizinine kopyala
COPY . .

# Servisin çalışacağı portu belirt
EXPOSE 8000

# Uygulamayı çalıştır
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]