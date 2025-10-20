# services/ml_air_quality_prediction_service/app.py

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
MODEL_PATH = "air_quality_model.joblib"

# Zaman serisi/regresyon modelini oluştur ve yükle (eğer diskte yoksa)
# Bu model, çeşitli faktörlere göre PM2.5 değerini tahmin eder.
if not os.path.exists(MODEL_PATH):
    print(f"Model {MODEL_PATH} bulunamadı, basit bir model oluşturuluyor.")
    # Örnek veri: [sıcaklık, nem, rüzgar hızı, GÖRÜNTÜDEN GELEN PUS SEVİYESİ] -> PM2.5
    X_train = np.array([[25, 60, 10, 0], [10, 80, 2, 2], [30, 40, 20, 1]]) 
    y_train = np.array([35.0, 50.0, 20.0]) # PM2.5 değeri
    model = LinearRegression()
    model.fit(X_train, y_train)
    joblib.dump(model, MODEL_PATH)
    print("Model oluşturuldu ve kaydedildi.")

model = joblib.load(MODEL_PATH)
print("Zaman serisi hava kalitesi tahmin modeli başarıyla yüklendi.")

def main():
    """
    RabbitMQ'yu dinleyen ve görüntü işleme servisinden gelen verilerle
    hava kalitesi tahmini yapan ana worker fonksiyonu.
    """
    # RabbitMQ bağlantısını yeniden deneme mekanizması ile kur
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            channel = connection.channel()
            channel.exchange_declare(exchange='ml_input_exchange', exchange_type='direct', durable=True)
            
            # Sadece bu servise özel bir kuyruk oluştur ve exchange'e bağla
            result = channel.queue_declare(queue='', exclusive=True, durable=True)
            queue_name = result.method.queue
            channel.queue_bind(exchange='ml_input_exchange', queue=queue_name, routing_key='ml.input.environment')

            print(' [*] Hava kalitesi tahmini için görüntü verisi bekleniyor.')

            def callback(ch, method, properties, body):
                try:
                    # Görüntü işleme servisinden gelen veriyi al
                    data = json.loads(body)
                    haze_level = data.get("haze_level_index") # 0: Net, 1: Orta, 2: Yoğun
                    print(f" [ML-In] Görüntüden çıkarılan pus seviyesi alındı: {haze_level}")

                    # Bu veriyi kendi modelimiz için bir girdi olarak kullanalım.
                    # Diğer verileri (sıcaklık vb.) varsayımsal olarak alıyoruz.
                    # Gerçek bir sistemde bu veriler başka sensörlerden gelirdi.
                    current_temp = 22.0
                    current_humidity = 65.0
                    current_wind = 5.0
                    
                    features = pd.DataFrame([[current_temp, current_humidity, current_wind, haze_level]])
                    
                    # Tahmini yap
                    predicted_pm25 = model.predict(features)

                    print(f" [ML-Out] Gelecek periyot için tahmini PM2.5 değeri: {predicted_pm25[0]:.2f} µg/m³")
                    
                    # Bu tahmin sonucu veritabanına yazılabilir veya başka bir servise gönderilebilir.

                    ch.basic_ack(delivery_tag=method.delivery_tag)
                except Exception as e:
                    print(f"Tahmin yapılırken hata: {e}")

            channel.basic_consume(queue=queue_name, on_message_callback=callback)
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ'ya bağlanılamadı. 5 saniye içinde tekrar denenecek...")
            time.sleep(5)
        except KeyboardInterrupt:
            print('Durduruldu')
            break

from prometheus_client import start_http_server, Summary
import threading

# Örnek metrik (özelleştirebilirsin)
REQUEST_TIME = Summary('request_processing_seconds', 'Time spent processing request')

# Prometheus HTTP servisini ayrı thread'de başlat (8000 portundan dinleyecek)
def start_prometheus_server():
    start_http_server(8000)

threading.Thread(target=start_prometheus_server, daemon=True).start()


if __name__ == '__main__':
    main()

