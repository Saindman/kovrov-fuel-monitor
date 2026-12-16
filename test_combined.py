
import json
import math
import os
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

FUEL_LABELS = {
    "92": "АИ-92",
    "AI92": "АИ-92",
    "AI-92": "АИ-92",
    "95": "АИ-95",
    "AI95": "АИ-95",
    "AI-95": "АИ-95",
    "95+": "АИ-95+",
    "98": "АИ-98",
    "100": "АИ-100",
    "ДТ": "ДТ",
    "DT": "ДТ",
    "DIESEL": "ДТ",
    "Р”Рў": "ДТ",
}


def get_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "KovrovFuelMonitor/1.0"}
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


def station_name(station):
    return station.get("name") or station.get("brand") or "Без названия"


def station_address(station):
    return station.get("addr") or station.get("address") or "Адрес не указан"


def normalize_fuel(value):
    raw = str(value).strip()
    key = raw.upper()
    return FUEL_LABELS.get(raw, FUEL_LABELS.get(key, raw))


def source1_fuels(station):
    result = set()
    raw = station.get("fuels_now") or ""
    if not isinstance(raw, str):
        return result

    for item in raw.split(","):
        item = item.strip()
        if item:
            result.add(normalize_fuel(item))
    return result


def source2_fuels(station):
    result = {}
    fuels = station.get("fuels") or {}

    if isinstance(fuels, dict):
        for code, info in fuels.items():
            if not isinstance(info, dict):
                continue

            label = info.get("label") or normalize_fuel(code)
            result[normalize_fuel(label)] = info.get("available")

    return result


def match_stations(source1, source2):
    candidates = []

    for i, a in enumerate(source1):
        for j, b in enumerate(source2):
            try:
                distance = distance_m(a, b)
            except (KeyError, TypeError, ValueError):
                continue

            if distance <= 35:
                candidates.append((distance, i, j))

    candidates.sort()
    used1, used2, matches = set(), set(), {}

    for distance, i, j in candidates:
        if i in used1 or j in used2:
            continue
        used1.add(i)
        used2.add(j)
        matches[i] = (j, distance)

    return matches



def station_report(a, b):
    name = station_name(a)
    address = station_address(a)

    f1 = source1_fuels(a)
    f2 = source2_fuels(b) if b is not None else {}

    lines = [
        f"⛽ {name}",
        f"📍 {address}"
    ]

    all_fuels = sorted(f1 | set(f2))

    if not all_fuels:
        lines.append("Нет данных о наличии топлива.")
        return "\n".join(lines)

    for fuel in all_fuels:
        first_yes = fuel in f1
        second_status = f2.get(fuel)

        if first_yes and second_status is True:
            score = 90
            status = "оба источника сообщают о наличии"

        elif first_yes and second_status is False:
            score = 30
            status = "источники расходятся"

        elif first_yes or second_status is True:
            score = 65
            status = "наличие подтверждает один источник"

        else:
            score = None
            status = "недостаточно данных"

        if score is None:
            lines.append(
                f"• {fuel}: {status}; оценка не рассчитана"
            )
        else:
            lines.append(
                f"• {fuel}: {score}% — {status}"
            )

    lines.append(
        "\n⚠️ Процент — предварительный индекс уверенности, "
        "не реальная вероятность заправиться."
    )

    return "\n".join(lines)




def send_telegram(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    chunks = []
    current = ""

    for block in text.split("\n\n"):
        candidate = current + ("\n\n" if current else "") + block
        if len(candidate) > 3500:
            if current:
                chunks.append(current)
            current = block
        else:
            current = candidate

    if current:
        chunks.append(current)

    for chunk in chunks:
        payload = json.dumps({
            "chat_id": chat_id,
            "text": chunk
        }).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("ok"):
            raise RuntimeError("Telegram не принял сообщение")

    print("Тестовое сообщение отправлено в Telegram.")



def main():
    source1 = get_stations(get_json(URL1))
    source2 = get_stations(get_json(URL2))
    matches = match_stations(source1, source2)

    print("Источник 1:", len(source1), "АЗС")
    print("Источник 2:", len(source2), "АЗС")
    print("Сопоставлено:", len(matches))

    reports = [
        "⛽ ТЕСТ ОБЪЕДИНЕНИЯ ИСТОЧНИКОВ — КОВРОВ",
        "Названия и адреса взяты из первого источника.",
        "Отсутствие данных не означает отсутствие топлива."
    ]

    for i, station in enumerate(source1):
        match = matches.get(i)
        other = source2[match[0]] if match else None

        report = station_report(station, other)

        if not isinstance(report, str) or not report.strip():
            report = (
                f"⛽ {station_name(station)}\n"
                f"📍 {station_address(station)}\n"
                "Нет данных о наличии топлива."
            )

        if other is None:
            report += "\n⚠️ Совпадение во втором источнике не найдено."

        reports.append(report)

    send_telegram("\n\n".join(reports))



if __name__ == "__main__":
    main()
