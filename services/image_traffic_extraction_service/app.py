import os
import pika
import json
import torch
import torchvision.transforms as transforms
from PIL import Image
import io
from fastapi import FastAPI, File, UploadFile, HTTPException
from model.architecture import build_vehicle_counter_model

# Ortam Değişkenleri
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
MODEL_PATH = "trained_vehicle_model.pth"

# Modeli ve FastAPI uygulamasını başlat
app = FastAPI(title="Image-based Traffic Extraction Service")
model = build_vehicle_counter_model()

# Eğer eğitilmiş model dosyası varsa yükle, yoksa uyar
if os.path.exists(MODEL_PATH):
    model.load_state_dict(torch.load(MODEL_PATH))
    print(f"Model '{MODEL_PATH}' başarıyla yüklendi.")
else:
    print(f"UYARI: Eğitilmiş model '{MODEL_PATH}' bulunamadı. Lütfen önce modeli eğitin.")

model.eval() # Modeli tahminleme (evaluation) moduna al

# Görüntüleri modele uygun formata getirmek için dönüşüm zinciri
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

@app.post("/extract/traffic")
async def extract_traffic_data(file: UploadFile = File(...)):
    """
    Bir görüntü dosyasını alır, içindeki araç sayısını tahmin eder ve
    sonucu RabbitMQ'ya gönderir.
    """
    try:
        # Görüntüyü oku ve dönüştür
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        input_tensor = transform(image).unsqueeze(0) # Batch boyutu ekle

        # Model ile tahmin yap
        with torch.no_grad():
            predicted_count = model(input_tensor)

        # Sonucu al (tensörden sayıya çevir)
        vehicle_count = round(predicted_count.item())

        # Sonucu RabbitMQ'ya gönder
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        # Yeni bir exchange tanımlıyoruz, ML girdileri için
        channel.exchange_declare(exchange='ml_input_exchange', exchange_type='direct', durable=True)

        payload = {"vehicle_count": vehicle_count, "source_image_name": file.filename}

        channel.basic_publish(
            exchange='ml_input_exchange',
            routing_key='ml.input.traffic',
            body=json.dumps(payload),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        connection.close()
        print(f"Araç sayısı tahmini ({vehicle_count}) 'ml.input.traffic' anahtarıyla kuyruğa gönderildi.")

        return {"estimated_vehicle_count": vehicle_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))