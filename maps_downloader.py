import os
import math
import requests
import time

# --- НАСТРОЙКИ ЗОН (Список нужных локаций) ---
REGIONS = [
    {
        "name": "Ворзель - Немешаево - Михайловка-Рубежовка",
        "lat_max": 50.551939,
        "lat_min": 50.560222,
        "lon_min": 30.127888,
        "lon_max": 30.140086
    }
    # {
    #     "name": "КПИ Парк и Кампус",
    #     "lat_max": 50.4545, "lat_min": 50.4400,
    #     "lon_min": 30.4400, "lon_max": 30.4700
    # },
    # {
    #     "name": "Kyiv region low zoom",
    #     "lat_max": 50.664, "lat_min": 50.264,
    #     "lon_min": 29.8819, "lon_max": 31.3727
    # }
]

ZOOM_MIN = 10
ZOOM_MAX = 23

# Google Гибрид (Спутник + Дороги)
# TILE_SERVER = "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}"
# TILE_SERVER = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
# TILE_SERVER = "https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
# TILE_SERVER = "https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}"


HEADERS = {'User-Agent': 'RoverGCS_DiplomaProject/1.0'}


def deg2num(lat_deg, lon_deg, zoom):
    """Преобразует координаты в номера тайлов (X, Y)"""
    lat_rad = math.radians(lat_deg)
    n = 2.0 ** zoom
    xtile = int((lon_deg + 180.0) / 360.0 * n)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return xtile, ytile


def download_tiles():
    total_downloaded = 0
    print("Начинаем загрузку карт...")

    # Проходим циклом по каждой зоне из нашего списка
    for region in REGIONS:
        print(f"\n======================================")
        print(f"🌍 НАЧАЛО ЗАГРУЗКИ ЗОНЫ: {region['name']}")
        print(f"======================================")

        for z in range(ZOOM_MIN, ZOOM_MAX + 1):
            x_min, y_max = deg2num(region['lat_min'], region['lon_min'], z)
            x_max, y_min = deg2num(region['lat_max'], region['lon_max'], z)

            print(f"\n--- Зум {z} ({region['name']}) ---")
            for x in range(x_min, x_max + 1):
                for y in range(y_min, y_max + 1):
                    folder_path = f"maps/{z}/{x}"
                    file_path = f"{folder_path}/{y}.png"

                    os.makedirs(folder_path, exist_ok=True)

                    if os.path.exists(file_path):
                        continue

                    url = TILE_SERVER.format(z=z, x=x, y=y)
                    try:
                        response = requests.get(url, headers=HEADERS, timeout=5)
                        if response.status_code == 200:
                            with open(file_path, 'wb') as f:
                                f.write(response.content)
                            total_downloaded += 1
                            print(f"Скачан тайл: {z}/{x}/{y}")
                            time.sleep(0.2)  # Безопасная пауза
                        else:
                            print(f"Ошибка {response.status_code} для тайла {z}/{x}/{y}")
                    except Exception as e:
                        print(f"Ошибка соединения: {e}")

    print(f"\n✅ Загрузка полностью завершена! Скачано новых тайлов: {total_downloaded}")


if __name__ == "__main__":
    download_tiles()