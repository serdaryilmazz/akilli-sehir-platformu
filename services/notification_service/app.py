import os
import pika
import json
import time

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")

def main():
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            channel = connection.channel()
            channel.queue_declare(queue='notifications_queue', durable=True)
            print(' [*] Bildirimler için bekleniyor. Çıkmak için CTRL+C basın')

            def callback(ch, method, properties, body):
                try:
                    message = json.loads(body)
                    print("\n" + "="*50)
                    print("!!! YENİ BİLDİRİM !!!")
                    print(f"  Tür: {message.get('type')}")
                    print(f"  Alıcı: {message.get('recipient')}")
                    print(f"  Konu: {message.get('subject')}")
                    print(f"  Mesaj: {message.get('body')}")
                    print("="*50 + "\n")
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                except Exception as e:
                    print(f"Bildirim işlenirken hata: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue='notifications_queue', on_message_callback=callback)
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ'ya bağlanılamadı. 5 saniye içinde tekrar denenecek...")
            time.sleep(5)
        except KeyboardInterrupt:
            print('Durduruldu')
            break

if __name__ == '__main__':
    main()