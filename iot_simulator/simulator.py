import pandas as pd
import requests
import time
import json
import itertools
import os

# API Gateway üzerinden ingest servislerinin adresleri
# docker-compose.yml içindeki Kong portu 8000 olarak ayarlandı
API_GATEWAY_URL = "http://localhost:8000"
TRAFFIC_INGEST_URL = f"{API_GATEWAY_URL}/ingest/traffic"
ENVIRONMENT_INGEST_URL = f"{API_GATEWAY_URL}/ingest/environment"

def simulate_data_stream():
    """
    Veri setlerini okur ve döngüsel olarak veri akışını simüle eder.
    Verileri doğrudan ingest servislerine değil, API Gateway üzerinden gönderir.
    """
    try:
        # Veri setlerini pandas ile oku
        # __file__ kullanarak script'in çalıştığı dizine göre dosya yolunu belirle
        script_dir = os.path.dirname(__file__)
        traffic_df = pd.read_csv(os.path.join(script_dir, '../datasets/traffic_data.csv'))
        env_df = pd.read_csv(os.path.join(script_dir, '../datasets/environment_data.csv'))
        print("Veri setleri başarıyla yüklendi.")
    except FileNotFoundError:
        print("Hata: 'datasets' klasöründeki CSV dosyaları bulunamadı.")
        print("Lütfen 'traffic_data.csv' ve 'environment_data.csv' dosyalarının doğru yerde olduğundan emin olun.")
        return

    print("IoT simülasyonu başlıyor... Çıkmak için CTRL+C'ye basın.")

    # İki veri setini birleştirerek sonsuz bir döngü oluştur
    # itertools.cycle sayesinde veri seti bittiğinde tekrar başa döner
    stream = itertools.cycle(zip(traffic_df.iterrows(), env_df.iterrows()))

    for (traffic_index, traffic_row), (env_index, env_row) in stream:
        try:
            # Trafik verisini hazırla ve gönder
            traffic_payload = traffic_row.to_dict()
            print(f"Gönderilen Trafik Verisi: {traffic_payload}")
            # API Gateway üzerinden ilgili yola POST isteği gönder
            requests.post(TRAFFIC_INGEST_URL, data=json.dumps(traffic_payload), headers={'Content-Type': 'application/json'})
            
            # 2 saniye bekle
            time.sleep(2)

            # Çevre verisini hazırla ve gönder
            env_payload = env_row.to_dict()
            print(f"Gönderilen Çevre Verisi: {env_payload}")
            # API Gateway üzerinden ilgili yola POST isteği gönder
            requests.post(ENVIRONMENT_INGEST_URL, data=json.dumps(env_payload), headers={'Content-Type': 'application/json'})

            # 2 saniye daha bekle
            time.sleep(2)

        except requests.exceptions.ConnectionError as e:
            print(f"Hata: API Gateway'e bağlanılamadı. Docker servislerinin çalıştığından emin olun. {e}")
            time.sleep(10) # Bağlantı hatası durumunda 10 saniye bekle ve tekrar dene
        except KeyboardInterrupt:
            print("\nSimülasyon durduruldu.")
            break
        except Exception as e:
            print(f"Beklenmedik bir hata oluştu: {e}")
            time.sleep(5)


if __name__ == "__main__":
    # Docker servislerinin (özellikle API Gateway) başlaması için biraz bekle
    print("Docker servislerinin başlaması için 20 saniye bekleniyor...")
    time.sleep(20)
    simulate_data_stream()