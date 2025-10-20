FROM python:3.9-slim
WORKDIR /app

# Gerekli sistem kütüphanelerini yükle (OpenCV için)
RUN apt-get update && apt-get install -y libgl1-mesa-glx

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Modeli eğitmek için bu komut CI/CD pipeline'ında çalıştırılabilir
# RUN python training/train.py

# Konteyner başlatıldığında servis çalışsın
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]