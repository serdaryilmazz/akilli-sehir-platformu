import os
import pika
import json
import time

# RabbitMQ bağlantı bilgileri
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")

def connect_to_rabbitmq():
    """RabbitMQ'ya yeniden deneme mekanizması ile bağlanır."""
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            print("RabbitMQ'ya başarıyla bağlanıldı.")
            return connection
        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ'ya bağlanılamadı. 5 saniye içinde tekrar denenecek...")
            time.sleep(5)

def main():
    connection = connect_to_rabbitmq()
    channel = connection.channel()

    # Exchange'leri ve kuyrukları tanımla (durable=True ile kalıcı yapılır)
    channel.exchange_declare(exchange='raw_data_exchange', exchange_type='direct', durable=True)
    channel.exchange_declare(exchange='processed_data_exchange', exchange_type='direct', durable=True)

    # Gelen tüm ham verileri alacak tek bir kuyruk
    channel.queue_declare(queue='raw_data_queue', durable=True)
    channel.queue_bind(exchange='raw_data_exchange', queue='raw_data_queue', routing_key='traffic.sensor.raw')
    channel.queue_bind(exchange='raw_data_exchange', queue='raw_data_queue', routing_key='environment.sensor.raw')

    print(' [*] Ön işleme için mesajlar bekleniyor. Çıkmak için CTRL+C basın')

    def callback(ch, method, properties, body):
        """Kuyruktan mesaj alındığında çalışacak fonksiyon."""
        try:
            data = json.loads(body)
            print(f" [x] Alındı: {method.routing_key}:{data}")

            # Basit ön işleme: Veriye işlem zaman damgası ekle
            data['processing_timestamp_utc'] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

            # Yeni routing key'i oluştur (örn: traffic.sensor.raw -> traffic.sensor.processed)
            new_routing_key = method.routing_key.replace('.raw', '.processed')

            # İşlenmiş veriyi ilgili exchange'e gönder
            channel.basic_publish(
                exchange='processed_data_exchange',
                routing_key=new_routing_key,
                body=json.dumps(data),
                properties=pika.BasicProperties(delivery_mode=2) # Kalıcı mesaj
            )
            print(f" [v] İşlendi ve Gönderildi: {new_routing_key}")

            # Mesajı işledikten sonra kuyruktan silmek için onayla (acknowledgement)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"Mesaj işlenirken hata oluştu: {e}")
            # Hata durumunda mesajı reddet ve tekrar kuyruğa ekleme (isteğe bağlı)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    # Kaliteli hizmet (QoS): Bu worker'ın aynı anda sadece 1 mesajı işlemesini sağla
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='raw_data_queue', on_message_callback=callback)
    channel.start_consuming()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Durduruldu')