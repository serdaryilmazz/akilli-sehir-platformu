import os
import pika
import json
from fastapi import FastAPI, Request, HTTPException, status
from prometheus_fastapi_instrumentator import Instrumentator 

# FastAPI uygulamasını oluştur
app = FastAPI(title="Environment Sensor Ingest Service")

Instrumentator().instrument(app).expose(app)

# RabbitMQ bağlantı bilgileri ortam değişkenlerinden alınır
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")

# Uygulama başladığında metrik sunucusunu başlatmak için.
@app.on_event("startup")
async def startup_event():
    pass

@app.post("/ingest", status_code=status.HTTP_202_ACCEPTED)
async def ingest_data(request: Request):
    """
    Çevre sensörlerinden gelen verileri alır ve RabbitMQ'ya iletir.
    """
    try:
        data = await request.json()
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.exchange_declare(exchange='raw_data_exchange', exchange_type='direct', durable=True)
        channel.basic_publish(
            exchange='raw_data_exchange',
            routing_key='environment.sensor.raw',
            body=json.dumps(data),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" [x] Gönderildi: environment.sensor.raw: {data}")
        connection.close()
        return {"status": "success", "message": "Data accepted for processing"}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@app.get("/health")
def health_check():
    """Servisin ayakta olup olmadığını kontrol etmek için basit bir endpoint."""
    return {"status": "ok"}

from prometheus_client import start_http_server, Summary
import threading

# Örnek metrik (özelleştirebilirsin)
REQUEST_TIME = Summary('request_processing_seconds', 'Time spent processing request')

# Prometheus HTTP servisini ayrı thread'de başlat (8000 portundan dinleyecek)
def start_prometheus_server():
    start_http_server(8000)

threading.Thread(target=start_prometheus_server, daemon=True).start()
