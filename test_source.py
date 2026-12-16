
import json
import urllib.request
from urllib.parse import quote

API_URL = (
    "https://gde-benzin.ru/api/stations?bbox="
    + quote("56.30,41.25,56.42,41.40", safe=",")
)

request = urllib.request.Request(
    API_URL,
    headers={"User-Agent": "KovrovFuelMonitor/1.0"}
)

print("Проверяю второй источник...")

with urllib.request.urlopen(request, timeout=25) as response:
    print("HTTP:", response.status)
    data = json.loads(response.read().decode("utf-8"))

if not isinstance(data, dict):
    raise RuntimeError("Неожиданный формат ответа API")

stations = data.get("stations", [])

print("Всего АЗС:", data.get("count", len(stations)))
print("Получено в ответе:", len(stations))
print("Выдача обрезана:", data.get("truncated", "не указано"))

for station in stations[:5]:
    print("---")
    print("Название:", station.get("name", "без названия"))
    print("Адрес:", station.get("address", station.get("addr", "")))
    print("Статус:", station.get("status", "не указан"))
    print("Виды топлива:", station.get("fuels", "не указаны"))
    print("ID:", station.get("id", station.get("osm_id", "")))

print("Проверка второго источника завершена.")
