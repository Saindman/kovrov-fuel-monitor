
import json
import math
import urllib.request
from urllib.parse import quote

URL1 = (
    "https://gdebenz.ru/api/stations"
    "?lat1=56.30&lon1=41.25&lat2=56.42&lon2=41.40"
)

URL2 = (
    "https://gde-benzin.ru/api/stations?bbox="
    + quote("56.30,41.25,56.42,41.40", safe=",")
)


def get_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "KovrovFuelMonitor/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def distance_m(a, b):
    lat1, lon1 = math.radians(a["lat"]), math.radians(a["lon"])
    lat2, lon2 = math.radians(b["lat"]), math.radians(b["lon"])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
    return 6371000 * 2 * math.asin(math.sqrt(h))


a = get_json(URL1)
b = get_json(URL2)

if isinstance(a, dict):
    a = a.get("stations", [])
if isinstance(b, dict):
    b = b.get("stations", [])

print("Источник 1:", len(a), "АЗС")
print("Источник 2:", len(b), "АЗС")
print("\nСовпадения в радиусе 35 метров:")

matches = set()

for x in a:
    best = None
    for i, y in enumerate(b):
        try:
            d = distance_m(x, y)
        except (KeyError, TypeError, ValueError):
            continue
        if best is None or d < best[0]:
            best = (d, i, y)

    if best and best[0] <= 35:
        d, i, y = best
        matches.add(i)
        print(
            f'{x.get("name")} <-> {y.get("name")}: '
            f'{d:.1f} м'
        )

print("\nСовпавших пар:", len(matches))
print("Ориентировочно уникальных АЗС:", len(a) + len(b) - len(matches))
print("\nАЗС второго источника без совпадения:")

for i, y in enumerate(b):
    if i not in matches:
        print(
            y.get("name"),
            "|",
            y.get("address", ""),
            "|",
            y.get("lat"),
            y.get("lon")
        )
