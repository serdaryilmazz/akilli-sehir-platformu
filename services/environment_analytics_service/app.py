# services/environment_analytics_service/app.py

import os
import json
import pika
from fastapi import FastAPI
from influxdb_client import InfluxDBClient, Point, WriteOptions
from threading import Thread
import psycopg2
from prometheus_fastapi_instrumentator import Instrumentator  

# Ortam Değişkenleri
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://influxdb:8086")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "my-super-secret-token")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "my-org")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "smart_city_bucket")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "smart_city_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")

# InfluxDB Client
influx_client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)
write_api = influx_client.write_api(write_options=WriteOptions(batch_size=1))
    
# FastAPI App
app = FastAPI(title="Environment Analytics Service")

# Prometheus metriklerini sunmak için /metrics endpoint'ini oluşturur.
Instrumentator().instrument(app).expose(app)

def get_db_connection():
    """PostgreSQL veritabanına bağlantı oluşturur."""
    return psycopg2.connect(
        host=POSTGRES_HOST,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD
    )

def rabbitmq_consumer():
    """RabbitMQ'dan işlenmiş çevre verilerini dinleyen worker."""
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()
    channel.exchange_declare(exchange='processed_data_exchange', exchange_type='direct', durable=True)
    
    result = channel.queue_declare(queue='', exclusive=True, durable=True)
    queue_name = result.method.queue
    channel.queue_bind(exchange='processed_data_exchange', queue=queue_name, routing_key='environment.sensor.processed')

    print(' [*] Çevre analizi için mesajlar bekleniyor.')

    def callback(ch, method, properties, body):
        data = json.loads(body)
        print(f" [A] Çevre Verisi Alındı: {data}")
        
        try:
            point = Point("environment_measurement") \
                .tag("sensor_id", data.get("sensor_id")) \
                .field("pm25", float(data.get("pm25", 0.0))) \
                .field("temperature", float(data.get("temperature", 0.0))) \
                .field("humidity", float(data.get("humidity", 0.0))) \
                .time(data.get("timestamp"))
            write_api.write(bucket=INFLUXDB_BUCKET, org=INFLUXDB_ORG, record=point)
            print(f" [DB] InfluxDB'ye yazıldı: {point.to_line_protocol()}")
        except Exception as e:
            print(f"InfluxDB'ye yazarken hata: {e}")

        if data.get("pm25", 0) > 40.0:
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO environment_events (sensor_id, event_type, pm25_value, occurred_at) VALUES (%s, %s, %s, %s)",
                    (data.get("sensor_id"), 'HIGH_POLLUTION', data.get("pm25"), data.get("timestamp"))
                )
                conn.commit()
                cur.close()
                conn.close()
                print(f" [DB] Postgres'e yüksek kirlilik olayı kaydedildi.")
                
                notification_msg = {
                    "type": "email",
                    "recipient": "admin@smartcity.com",
                    "subject": "Yüksek Hava Kirliliği Uyarısı!",
                    "body": f"Sensör {data.get('sensor_id')} PM2.5 değerini {data.get('pm25')} olarak ölçtü."
                }
                channel.basic_publish(exchange='', routing_key='notifications_queue', body=json.dumps(notification_msg))
                print(f" [N] Bildirim kuyruğuna mesaj gönderildi.")
            except Exception as e:
                print(f"Postgres/Bildirim hatası: {e}")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=queue_name, on_message_callback=callback)
    channel.start_consuming()

@app.on_event("startup")
async def startup_event():
    """Uygulama başladığında metrik sunucusunu ve RabbitMQ consumer'ını başlat."""
    # <-- DEĞİŞİKLİK: Tablo oluşturma kodu kaldırıldı.
    
    thread = Thread(target=rabbitmq_consumer)
    thread.daemon = True
    thread.start()

@app.get("/api/environment/events/latest")
def get_latest_events(limit: int = 10):
    """Postgres'teki son çevre olaylarını getirir."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT sensor_id, event_type, pm25_value, occurred_at FROM environment_events ORDER BY occurred_at DESC LIMIT %s", (limit,))
        events = cur.fetchall()
        cur.close()
        conn.close()
        return [{"sensor_id": row[0], "event_type": row[1], "pm25_value": row[2], "occurred_at": row[3]} for row in events]
    except Exception as e:
        return {"error": str(e)}

@app.get("/health")
def health_check():
    return {"status": "ok"}


from prometheus_client import start_http_server, Summary
import threading

# Örnek metrik (özelleştirebilirsin)
REQUEST_TIME = Summary('request_processing_seconds', 'Time spent processing request')

# Prometheus HTTP servisini ayrı thread'de başlat (8000 portundan dinleyecek)
def start_prometheus_server():
    start_http_server(8000)

threading.Thread(target=start_prometheus_server, daemon=True).start()
