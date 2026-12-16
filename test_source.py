
import json
import urllib.request
from urllib.parse import quote

url = (
    "https://gde-benzin.ru/api/stations?bbox="
    + quote("56.30,41.25,56.42,41.40", safe=",")
)

request = urllib.request.Request(
    url,
    headers={"User-Agent": "KovrovFuelMonitor/1.0"}
)

with urllib.request.urlopen(request, timeout=25) as response:
    data = json.loads(response.read().decode("utf-8"))

stations = data.get("stations", [])

print("Всего АЗС:", len(stations))

for station in stations:
    print("\n---")
    print("Название:", station.get("name"))
    print("ID:", station.get("id", station.get("osm_id")))
    print("Координаты:", {
        key: value
        for key, value in station.items()
        if key in ("lat", "lon", "latitude", "longitude",
                   "lng", "location", "coordinates")
    })
    print("Ключи объекта:", list(station.keys()))
    print("Топливо:", json.dumps(
        station.get("fuels", {}),
        ensure_ascii=False
    ))
