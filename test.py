import requests
import time

# Настройки твоего API
API_URL = "http://localhost:8000/api/v1/satellites/from-celestrak"
API_KEY = "stk_vaz84VTg2uBboYAR6-BEp5-F7qpMLlYaUelZayAmlCw" # Замени на свой реальный ключ

# Основные категории Celestrak (включая самые большие)
GROUPS_TO_LOAD = [
    "stations",     # Космические станции
    "active",       # Все активные спутники
    "analyst",      # Объекты без официального NORAD ID
    "1999-025",     # Обломки китайского спутника Fengyun-1C (их очень много)
    "iridium-33-debris", # Обломки от столкновения Iridium 33 и Космос-2251
    "cosmos-2251-debris" 
]

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

print("🚀 Начинаем массовую загрузку спутников в базу...")

for group in GROUPS_TO_LOAD:
    print(f"📡 Загружаем группу: {group}...")
    try:
        response = requests.post(API_URL, headers=headers, json={"group": group}, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Успешно! Добавлено/обновлено спутников: {data.get('count', 'неизвестно')}")
        else:
            print(f"❌ Ошибка загрузки {group}: {response.status_code} - {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка соединения при загрузке {group}: {e}")
    
    # Делаем паузу, чтобы не заспамить Celestrak и не положить свою БД
    time.sleep(2)

print("\n🎉 Массовая загрузка завершена!")