
import json
import urllib.request
from urllib.parse import quote

url = (
    "https://sberazs.ru/api/stations?bbox="
    + quote("56.30,41.25,56.42,41.40", safe=",")
)

request = urllib.request.Request(
    url,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
    },
)

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        print("HTTP:", response.status)
        data = json.loads(response.read().decode("utf-8"))

    print("Тип ответа:", type(data).__name__)

    if isinstance(data, dict):
        print("Поля ответа:", list(data.keys()))
        stations = data.get("stations", [])
    elif isinstance(data, list):
        stations = data
    else:
        stations = []

    print("Количество станций:", len(stations))

    for station in stations[:5]:
        print("\n--- Станция ---")
        print(json.dumps(
            station,
            ensure_ascii=False,
            indent=2
        )[:3000])

except Exception as error:
    print("ОШИБКА:", repr(error))
