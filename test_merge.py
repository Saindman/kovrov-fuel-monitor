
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
        url,
        headers={"User-Agent": "KovrovFuelMonitor/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def get_stations(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("stations", [])
    return []


def distance_m(a, b):
    lat1 = math.radians(float(a["lat"]))
    lon1 = math.radians(float(a["lon"]))
    lat2 = math.radians(float(b["lat"]))
    lon2 = math.radians(float(b["lon"]))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
    return 6371000 * 2 * math.asin(math.sqrt(h))


def name_of(station):
    return (
        station.get("name")
        or station.get("brand")
        or "Без названия"
    )


def address_of(station):
    return station.get("addr") or station.get("address") or ""


def fuels_of_source1(station):
    fuels = station.get("fuels_now") or ""
    if isinstance(fuels, str):
        return [f.strip() for f in fuels.split(",") if f.strip()]
    return []


def fuels_of_source2(station):
    result = []
    fuels = station.get("fuels") or {}

    if isinstance(fuels, dict):
        for code, info in fuels.items():
            if isinstance(info, dict):
                label = info.get("label") or code
                available = info.get("available")
                if available is True:
                    result.append(f"{label}: есть")
                elif available is False:
                    result.append(f"{label}: нет")

    return result


source1 = get_stations(get_json(URL1))
source2 = get_stations(get_json(URL2))

print("Источник 1:", len(source1), "АЗС")
print("Источник 2:", len(source2), "АЗС")

# Формируем все возможные пары в пределах 35 метров.
candidates = []

for i, station1 in enumerate(source1):
    for j, station2 in enumerate(source2):
        try:
            distance = distance_m(station1, station2)
        except (KeyError, TypeError, ValueError):
            continue

        if distance <= 35:
            candidates.append((distance, i, j))

# Выбираем пары по расстоянию: одна запись — не более одного совпадения.
candidates.sort(key=lambda item: item[0])
used1 = set()
used2 = set()
matches = []

for distance, i, j in candidates:
    if i in used1 or j in used2:
        continue

    used1.add(i)
    used2.add(j)
    matches.append((distance, i, j))

print("\nПредполагаемые совпадения:")

for distance, i, j in matches:
    station1 = source1[i]
    station2 = source2[j]

    print(
        f'{name_of(station1)} <-> {name_of(station2)}: '
        f'{distance:.1f} м'
    )

    print("  Название для Telegram:", name_of(station1))
    print("  Адрес:", address_of(station1) or "не указан")

    fuels1 = fuels_of_source1(station1)
    fuels2 = fuels_of_source2(station2)

    print("  Топливо, источник 1:",
          ", ".join(fuels1) if fuels1 else "нет данных")
    print("  Топливо, источник 2:",
          ", ".join(fuels2) if fuels2 else "нет данных")

print("\nСовпавших пар:", len(matches))
print(
    "Ориентировочно уникальных АЗС:",
    len(source1) + len(source2) - len(matches)
)

print("\nАЗС источника 1 без пары:")
for i, station in enumerate(source1):
    if i not in used1:
        print(
            name_of(station),
            "|", address_of(station),
            "|", station.get("lat"),
            station.get("lon")
        )

print("\nАЗС источника 2 без пары:")
for j, station in enumerate(source2):
    if j not in used2:
        print(
            name_of(station),
            "|", address_of(station),
            "|", station.get("lat"),
            station.get("lon")
        )
