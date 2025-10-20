-- Bu script, veritabanı ilk kez oluşturulduğunda tabloları hazırlar.

-- Kullanıcı yönetimi için platform_users tablosu
CREATE TABLE IF NOT EXISTS platform_users (
    username VARCHAR(255) PRIMARY KEY,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Önemli trafik olaylarını kaydetmek için traffic_events tablosu
CREATE TABLE IF NOT EXISTS traffic_events (
    id SERIAL PRIMARY KEY,
    sensor_id VARCHAR(50) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    vehicle_count INTEGER,
    occurred_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Önemli çevre olaylarını kaydetmek için environment_events tablosu
CREATE TABLE IF NOT EXISTS environment_events (
    id SERIAL PRIMARY KEY,
    sensor_id VARCHAR(50) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    pm25_value REAL,
    occurred_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Başlangıç için örnek bir kullanıcı ekleyelim (şifre: admin)
-- Gerçek bir projede bu yapılmamalıdır.
INSERT INTO platform_users (username, hashed_password)
SELECT 'admin', '$2b$12$EixZaYVK1p7.A3g2gn0R0OZbB5DeZicsoC4NbGkXm2n8d9/9gopau'
WHERE NOT EXISTS (SELECT 1 FROM platform_users WHERE username = 'admin');