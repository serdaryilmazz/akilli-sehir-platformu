#!/bin/bash

# LÜTFEN DEĞİŞTİRİN: Docker Hub veya GitLab Registry kullanıcı adınızı buraya girin.
DOCKER_USERNAME="xramas" # Burayı kendi Docker kullanıcı adınızla güncellemeyi unutmayın!

echo "Docker imajları için kullanılacak kullanıcı adı: $DOCKER_USERNAME"

# Servisler ve imaj etiketleri
declare -A services
services=(
    ["sc-traffic-ingest"]="services/traffic_sensor_ingest_service"
    ["sc-env-ingest"]="services/environment_sensor_ingest_service"
    ["sc-preprocessing"]="services/data_preprocessing_service"
    ["sc-traffic-analytics"]="services/traffic_analytics_service"
    ["sc-env-analytics"]="services/environment_analytics_service"
    ["sc-user-mgmt"]="services/user_management_service"
    ["sc-notification"]="services/notification_service"
    ["sc-dashboard"]="services/smart_city_dashboard"
    # Yeni eklenen servisler
    ["sc-img-traffic-extraction"]="services/image_traffic_extraction_service"
    ["sc-img-env-extraction"]="services/image_environment_extraction_service"
    # Worker'a dönüşen ML servisleri
    ["sc-ml-traffic-worker"]="services/ml_traffic_prediction_service"
    ["sc-ml-air-worker"]="services/ml_air_quality_prediction_service"
    # API Gateway servisi manuel olarak eklenmeli veya otomatik algılanmalı
    ["sc-api-gateway"]="services/api_gateway"
)

# Adım 1: Docker Hub'a giriş yap
echo "Docker Hub'a giriş yapılıyor..."
# docker login komutunu önceden çalıştırdığınız varsayılır. Gerekirse burada ekleyin.
# echo "$DOCKER_PASSWORD" | docker login -u "$DOCKER_USERNAME" --password-stdin

# Adım 2: Tüm servis imajlarını build et ve push et
for service_name in "${!services[@]}"; do
    service_path=${services[$service_name]}
    image_tag="$DOCKER_USERNAME/$service_name:latest"
    
    echo "=================================================="
    echo "Build ediliyor: $image_tag"
    echo "Kaynak: $service_path"
    echo "=================================================="
    
    docker build -t "$image_tag" "$service_path"
    
    echo "Push ediliyor: $image_tag"
    docker push "$image_tag"
done

echo "Tüm imajlar başarıyla build edildi ve push edildi."

# Adım 3: Swarm ortamını hazırla (Eğer hazır değilse)
# docker swarm init komutunu genellikle yalnızca ilk kez çalıştırırsınız.
# Eğer Swarm zaten aktifse, bu komut hata verecektir, bu yüzden hata mesajını bastırmak iyidir.
echo "Docker Swarm ortamı başlatılıyor veya mevcut Swarm'a bağlanılıyor..."
#docker swarm init --advertise-addr $(hostname -I | awk '{print $1}') 2>/dev/null || echo "Swarm zaten aktif veya bu düğüm Swarm'a katılmış."
docker swarm init || echo "Swarm zaten aktif veya bu düğüm Swarm'a katılmış."

echo "Düğümler etiketleniyor..."
# Etiketleme, sadece Swarm yöneticisi düğüm üzerinde yapılır.
# Eğer tek düğümlü bir Swarm kullanıyorsanız, bu komut işe yarayacaktır.
# Çok düğümlü bir Swarm'da her düğümü ayrı ayrı etiketlemeniz gerekebilir.
NODE_ID=$(docker node ls -q --filter "role=manager" | head -n 1)
if [ -z "$NODE_ID" ]; then
    echo "Yönetici düğümü bulunamadı. Etiketleme atlanıyor."
else
    # Mevcut etiketleri korumak için önce temizleme yapmıyoruz, sadece ekliyoruz.
    docker node update --label-add country=turkey $NODE_ID
    docker node update --label-add country=germany $NODE_ID
    docker node update --label-add role=common $NODE_ID
    echo "Yönetici düğümü $NODE_ID etiketlendi: country=turkey, country=germany, role=common"
fi

# Adım 3.5: Gerekli Swarm overlay ağlarını oluştur (Sadece tek bir yığın olduğu için bu kısım hala geçerli)
echo "Gerekli Docker Swarm ağları oluşturuluyor..."
# --attachable bayrağı, uygulamaların bu ağlara doğrudan bağlanmasına izin verir.
# Eğer ağ zaten mevcutsa hata vermesini engellemek için "|| true" kullanılabilir.
docker network create --driver overlay --scope swarm --attachable common_net || true
docker network create --driver overlay --scope swarm --attachable turkey_net || true
docker network create --driver overlay --scope swarm --attachable germany_net || true
echo "Ağlar oluşturuldu."

# Adım 4: Tek bir stack'i dağıt
echo "Tüm Smart City servisleri tek bir stack altında dağıtılıyor..."
# Varsayılan olarak docker-stack.yml adını arar, bu yüzden '-c'ye gerek yoksa da belirtmek iyi bir pratiktir.
docker stack deploy -c ./docker-swarm/docker-stack.yml smartcity_unified_stack

echo "Dağıtım tamamlandı. 'docker service ls' komutu ile servislerin durumunu kontrol edebilirsiniz."