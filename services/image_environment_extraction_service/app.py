import os
import pika
import json
import torch
import torchvision.transforms as transforms
from PIL import Image
import io
from fastapi import FastAPI, File, UploadFile, HTTPException
from model.architecture import build_haze_classifier_model

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
MODEL_PATH = "trained_haze_model.pth"

app = FastAPI(title="Image-based Environment Extraction Service")
model = build_haze_classifier_model()

if os.path.exists(MODEL_PATH):
    model.load_state_dict(torch.load(MODEL_PATH))
    print(f"Model '{MODEL_PATH}' başarıyla yüklendi.")
else:
    print(f"UYARI: Eğitilmiş model '{MODEL_PATH}' bulunamadı.")

model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# Sınıfları anlamlı hale getirelim
haze_levels = {0: "Net", 1: "Orta Puslu", 2: "Yoğun Puslu"}

@app.post("/extract/environment")
async def extract_environment_data(file: UploadFile = File(...)):
    """
    Bir görüntü dosyasını alır, pusluluk seviyesini tahmin eder ve sonucu
    RabbitMQ'ya gönderir.
    """
    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        input_tensor = transform(image).unsqueeze(0)

        with torch.no_grad():
            outputs = model(input_tensor)
            _, predicted_class = torch.max(outputs, 1)

        haze_class = predicted_class.item()
        haze_description = haze_levels[haze_class]

        # RabbitMQ'ya gönder
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.exchange_declare(exchange='ml_input_exchange', exchange_type='direct', durable=True)

        payload = {"haze_level_index": haze_class, "haze_level_description": haze_description}

        channel.basic_publish(
            exchange='ml_input_exchange',
            routing_key='ml.input.environment',
            body=json.dumps(payload),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        connection.close()
        print(f"Hava durumu tahmini ({haze_description}) 'ml.input.environment' anahtarıyla kuyruğa gönderildi.")

        return {"estimated_haze_level": haze_description}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))