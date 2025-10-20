import os
import joblib
import json
import pika
import time
from sklearn.linear_model import LinearRegression
import numpy as np
import pandas as pd

# Ortam değişkenleri
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
MODEL_PATH = "traffic_model.joblib"

# Zaman serisi modelini oluştur ve yükle
if not os.path.exists(MODEL_PATH):
    X_train = np.array([[8, 1], [18, 1], [8, 6], [18, 6]])
    y_train = np.array([200, 500, 100, 250])
    model = LinearRegression()
    model.fit(X_train, y_train)
    joblib.dump(model, MODEL_PATH)
model = joblib.load(MODEL_PATH)
print("Zaman serisi trafik tahmin modeli yüklendi.")

def main():
    """
    RabbitMQ'yu dinleyen ve görüntü işleme servisinden gelen verilerle
    tahmin yapan ana worker fonksiyonu.
    """
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()
    channel.exchange_declare(exchange='ml_input_exchange', exchange_type='direct', durable=True)

    # Sadece bu servise özel bir kuyruk oluştur ve exchange'e bağla
    result = channel.queue_declare(queue='', exclusive=True, durable=True)
    queue_name = result.method.queue
    channel.queue_bind(exchange='ml_input_exchange', queue=queue_name, routing_key='ml.input.traffic')

    print(' [*] Trafik tahmini için görüntü verisi bekleniyor.')

    def callback(ch, method, properties, body):
        try:
            # Görüntü işleme servisinden gelen veriyi al
            data = json.loads(body)
            vehicle_count_from_image = data.get("vehicle_count")
            print(f" [ML-In] Görüntüden çıkarılan araç sayısı alındı: {vehicle_count_from_image}")

            # Bu veriyle kendi zaman serisi modelimizi çalıştırabiliriz
            # Örnek: Anlık yoğunluğa göre gelecekteki yoğunluğu ayarla
            # Bu kısım daha karmaşık bir mantık içerebilir.
            # Şimdilik basitçe gelen veriyi bir faktörle çarpalım.
            future_prediction = vehicle_count_from_image * 1.2 

            print(f" [ML-Out] Gelecek periyot için tahmini araç sayısı: {round(future_prediction)}")

            # Tahmin sonucunu başka bir kuyruğa gönderebilir veya DB'ye yazabiliriz.
            # ... (sonucu işleme kodu buraya gelir) ...

            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"Tahmin yapılırken hata: {e}")

    channel.basic_consume(queue=queue_name, on_message_callback=callback)
    channel.start_consuming()


from prometheus_client import start_http_server, Summary
import threading

# Örnek metrik (özelleştirebilirsin)
REQUEST_TIME = Summary('request_processing_seconds', 'Time spent processing request')

# Prometheus HTTP servisini ayrı thread'de başlat (8000 portundan dinleyecek)
def start_prometheus_server():
    start_http_server(8000)

threading.Thread(target=start_prometheus_server, daemon=True).start()



if __name__ == '__main__':
    try:
        # RabbitMQ'nun başlaması için bekle
        time.sleep(20)
        main()
    except KeyboardInterrupt:
        print('Durduruldu')