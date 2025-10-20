# services/user_management_service/app.py

import os
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import JWTError, jwt
import psycopg2
from psycopg2.extras import RealDictCursor
from prometheus_fastapi_instrumentator import Instrumentator 

# Güvenlik Ayarları
SECRET_KEY = os.getenv("SECRET_KEY", "a-very-secret-key-for-jwt")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Veritabanı Bilgileri
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "smart_city_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")

app = FastAPI(title="User Management Service")
# Prometheus metriklerini sunmak için /metrics endpoint'ini oluşturur.
Instrumentator().instrument(app).expose(app)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class User(BaseModel):
    username: str

class UserInDB(User):
    hashed_password: str

def get_db_connection():
    return psycopg2.connect(host=POSTGRES_HOST, dbname=POSTGRES_DB, user=POSTGRES_USER, password=POSTGRES_PASSWORD)

def get_user(username: str):
    conn = get_db_connection()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT * FROM platform_users WHERE username = %s", (username,))
        user = cur.fetchone()
    conn.close()
    if user:
        return UserInDB(**user)
    return None

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@app.on_event("startup")
def on_startup():
    """Uygulama başladığında metrik sunucusunu başlatır."""
    # <-- DEĞİŞİKLİK: Tablo oluşturma kodu kaldırıldı.
    pass

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/register")
async def register_user(form_data: OAuth2PasswordRequestForm = Depends()):
    if get_user(form_data.username):
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = pwd_context.hash(form_data.password)
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO platform_users (username, hashed_password) VALUES (%s, %s)", (form_data.username, hashed_password))
    conn.commit()
    conn.close()
    return {"message": "User registered successfully"}

from prometheus_client import start_http_server, Summary
import threading

# Örnek metrik (özelleştirebilirsin)
REQUEST_TIME = Summary('request_processing_seconds', 'Time spent processing request')

# Prometheus HTTP servisini ayrı thread'de başlat (8000 portundan dinleyecek)
def start_prometheus_server():
    start_http_server(8000)

threading.Thread(target=start_prometheus_server, daemon=True).start()
