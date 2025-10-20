# 🌐 Akıllı Şehir Yönetim Platformu

Bu proje, trafik ve çevre verilerini toplayan, analiz eden, işleyen ve görselleştiren mikroservis tabanlı bir platformdur. Amacı, şehir yönetimi için anlamlı metrikler ve tahminler sunarak karar destek sistemlerine katkı sağlamaktır.

Platform, API Gateway, web arayüzü, zaman serisi ve ilişkisel veritabanları, IoT simülasyonu, veri işleme, analitik ve makine öğrenmesi servisleri ile entegre çalışır.

---

## 📁 Proje Dosya Yapısı

```bash
akilli-sehir-platformu/
├── datasets/
│ ├── traffic_data.csv
│ └── environment_data.csv
│
├── docker-swarm/
│ ├── deploy.sh
│ ├── docker-compose.common.yml
│ ├── docker-compose.germany.yml
│ └── docker-compose.turkey.yml
│
├── grafana/
│ └── provisioning/
│ └── datasources/
│ └── datasource.yml
│
├── iot_simulator/
│ └── simulator.py
│
├── postgres/
│ └── init/
│ └── init.sql
│
├── prometheus/
│ └── prometheus.yml
│
├── rabbitmq/
│ └── definitions.json
│
├── services/
│ ├── api_gateway/
│ │ └── kong.yml
│ │
│ ├── data_preprocessing_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── environment_analytics_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── environment_sensor_ingest_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── ml_air_quality_prediction_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── ml_traffic_prediction_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── notification_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── smart_city_dashboard/
│ │ ├── components/
│ │ │ ├── EnvironmentChart.js
│ │ │ └── TrafficChart.js
│ │ ├── pages/
│ │ │ └── index.js
│ │ ├── Dockerfile
│ │ └── package.json
│ │
│ ├── traffic_analytics_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ ├── traffic_sensor_ingest_service/
│ │ ├── app.py
│ │ ├── Dockerfile
│ │ └── requirements.txt
│ │
│ └── user_management_service/
│ ├── app.py
│ ├── Dockerfile
│ └── requirements.txt
│
└── docker-compose.yml
```


---

## 🧩 Sistem Servisleri ve Erişim Bilgileri Tablosu

| Servis Adı | Açıklama | Versiyon | Erişim Adresi | Kullanıcı Adı | Şifre / Token |
|------------|----------|----------|----------------|----------------|----------------|
| **api_gateway** | Tüm isteklere tek giriş noktası | `kong:3.4` | http://localhost:8000 (Proxy)<br>http://localhost:8001 (Admin) | Yok | JWT ile korunur |
| **smart_city_dashboard** | Web arayüzü | Lokal Build | http://localhost:3000 | Yok | Yok |
| **postgres** | İlişkisel veritabanı | `postgres:14-alpine` | localhost:5432 | `user` | `password` |
| **influxdb** | Zaman serisi veritabanı | `influxdb:2.7-alpine` | http://localhost:8086 | `admin` | `password123`<br>**Token:** `my-super-secret-token` |
| **rabbitmq** | Mesaj kuyruğu sistemi | `rabbitmq:3.11-management` | http://localhost:15672 (UI)<br>amqp://localhost:5672 | `guest` | `guest` |
| **prometheus** | İzleme sistemi | `prom/prometheus:v2.45.0` | http://localhost:9090 | Yok | Yok |
| **grafana** | Dashboard görselleştirme | `grafana/grafana:9.5.3` | http://localhost:3001 | `admin` | `admin` |
| **traffic_sensor_ingest_service** | Trafik verilerini alır | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **environment_sensor_ingest_service** | Çevre verilerini alır | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **data_preprocessing_service** | Ham verileri işler | Lokal Build | Erişim yok | Yok | Yok |
| **traffic_analytics_service** | Trafik analizi yapar | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **environment_analytics_service** | Çevre analizi yapar | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **ml_traffic_prediction_service** | Trafik tahmini yapar | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **ml_air_quality_prediction_service** | Hava kalitesi tahmini | Lokal Build | (Gateway üzerinden) | Yok | Yok |
| **user_management_service** | Kimlik doğrulama hizmeti | Lokal Build | (Gateway üzerinden) | `admin` | `admin`<br>**JWT Secret:** `my-super-secret-key-for-local-dev` |
| **notification_service** | Bildirim servisi | Lokal Build | Erişim yok | Yok | Yok |

---

## 🚀 Sistemi Çalıştırma Kılavuzu

### 1. Gereksinimlerin Kurulumu

Bilgisayarınızda şu yazılımların kurulu olduğundan emin olun:
- Git
- Docker
- Docker Compose

### 2. Projeyi Klonlayın

```bash
git clone https://github.com/kullaniciadi/akilli-sehir-platformu.git
cd akilli-sehir-platformu
```

### 3. Sistemi Başlatın

```bash
docker-compose up --build -d
```

### 4. IoT Simülatörünü Çalıştırın

Yeni bir terminal açın

```bash
pip install pandas requests
python iot_simulator/simulator.py
```

### 5. Servis Arayüzlerine Erişim

* Web Arayüzü (Dashboard): http://localhost:3000
* Grafana: http://localhost:3001
* RabbitMQ: http://localhost:15672
* Prometheus: http://localhost:9090

### 6. Sistemi Durdurma

```bash
docker-compose down -v
```

## 🚀 Sistemi Çalıştırma Kılavuzu

Adım 1: Gereksinimlerin Kurulumu
Bilgisayarınızda Git, Docker ve Docker Compose'un en güncel versiyonlarının yüklü olduğundan emin olun.

Adım 2: Proje Dosyalarını Edinme
Proje dosyalarını bilgisayarınıza klonlayın (veya indirin) ve projenin ana dizinine gidin.

```bash
# Projeyi klonla (örnek URL)
git clone https://github.com/kullaniciadi/akilli-sehir-platformu.git

# Proje dizinine gir
cd akilli-sehir-platformu
```

Adım 3: Sistemi Başlatma
Tüm servisleri, veritabanlarını ve altyapıyı tek bir komutla başlatın.

```bash
# --build: Kodlarda değişiklik yaptıysanız imajları yeniden oluşturur.
# -d: Konteynerleri arka planda (detached mode) çalıştırır.
docker-compose up --build -d
```

Bu komutun tamamlanması birkaç dakika sürebilir, çünkü tüm servislerin Docker imajları oluşturulacak ve konteynerler başlatılacaktır.

Adım 4: IoT Simülatörünü Çalıştırma
Sistem ayağa kalktıktan sonra, sisteme veri akışını sağlamak için IoT simülatörünü çalıştırın.

Yeni bir terminal penceresi açın ve yine projenin ana dizininde olduğunuzdan emin olun.

Simülatörün ihtiyaç duyduğu Python kütüphanelerini yükleyin:

```bash
pip install pandas requests
```

Simülatörü çalıştırın:

```bash
python iot_simulator/simulator.py
```

Bu terminalde artık her birkaç saniyede bir veri gönderildiğine dair loglar görmeye başlayacaksınız.

Adım 5: Servis Arayüzlerine Erişme
Sistem artık çalışıyor! Yukarıdaki tablodaki "Erişim Adresi ve Portu" sütununu kullanarak servislerin arayüzlerine tarayıcınızdan erişebilirsiniz:

Ana Web Arayüzü: http://localhost:3000

Grafana (İzleme): http://localhost:3001

RabbitMQ Yönetim Paneli: http://localhost:15672

Prometheus: http://localhost:9090

Adım 6: Sistemi Durdurma
Çalışmayı bitirdiğinizde, tüm sistemi güvenli bir şekilde kapatmak için aşağıdaki komutu kullanın.

```bash
# Konteynerleri durdurur ve siler.
# -v: Konteynerlerle ilişkili volumeleri (veritabanı verileri vb.) de siler.
# Sıfırdan temiz bir başlangıç yapmak için -v parametresi önemlidir.
docker-compose down -v
```

3. Yardımcı ve Gerekli Docker Komutları
Bu proje üzerinde çalışırken hayatınızı kolaylaştıracak bazı temel Docker komutları ve açıklamaları:

Tüm Servislerin Durumunu Görme:
Projedeki tüm konteynerlerin anlık durumunu (çalışıyor, durduruldu, sağlıksız vb.) listeler.

```bash
docker-compose ps
```

* Servislerin Loglarını İzleme:
Sorunları tespit etmek ve servislerin ne yaptığını anlamak için en önemli komuttur.

```bash
# Tüm servislerin loglarını gösterir
docker-compose logs

# Belirli bir servisin loglarını canlı olarak takip eder (örn: traffic_analytics_service)
# -f (--follow): Canlı akışı sağlar. CTRL+C ile çıkılır.
docker-compose logs -f traffic_analytics_service
```

* Bir Konteynerin İçinde Komut Çalıştırma:
Hata ayıklama veya bir servisin içindeki durumu kontrol etmek için konteynerin içine bir komut satırı (shell) ile girebilirsiniz.

```bash
# postgres konteynerinin içine girip psql aracını çalıştırır
# Parametreler: [servis adı] [çalıştırılacak komut]
docker-compose exec postgres psql -U user -d smart_city_db

# traffic_analytics_service konteynerinin içine /bin/sh ile bir terminal açar
docker-compose exec traffic_analytics_service /bin/sh
```

* Servisleri Yeniden Başlatma:
Yapılandırma dosyalarını değiştirdiğinizde veya bir servis takıldığında yeniden başlatmak için kullanılır.

```bash
# Tüm servisleri yeniden başlatır
docker-compose restart

# Sadece api_gateway servisini yeniden başlatır
docker-compose restart api_gateway
```

* İmajları Yeniden Oluşturma (Servisleri Başlatmadan):
Sadece kodda değişiklik yaptınız ve imajları güncellemek istiyorsanız bu komutu kullanabilirsiniz.

```bash
# docker-compose.yml'deki tüm servislerin imajlarını yeniden build eder
docker-compose build

# Sadece belirli bir servisin imajını yeniden build eder
docker-compose build traffic_sensor_ingest_service
```

* Docker Sistemini Temizleme:
Zamanla biriken kullanılmayan konteyner, ağ ve imajları silerek diskte yer açar.

```bash
# Durdurulmuş tüm konteynerleri, kullanılmayan ağları ve "dangling" imajları siler
docker system prune

# DİKKAT: Kullanılmayan TÜM imajları (sadece dangling olanları değil) silmek için
docker system prune -a
```