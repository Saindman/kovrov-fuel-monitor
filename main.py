
import json
import os
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API_URL = (
    "https://gdebenz.ru/api/stations"
    "?lat1=56.30&lon1=41.25&lat2=56.42&lon2=41.40"
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()

FUEL_NAMES = {
    "92": "АИ-92",
    "95": "АИ-95",
    "98": "АИ-98",
    "100": "АИ-100",
    "ДТ": "Дизель",
    "ДТЗ": "Дизель",
    "АИ-92": "АИ-92",
    "АИ-95": "АИ-95",
    "АИ-98": "АИ-98",
    "АИ-100": "АИ-100",
}


def fix_text(value):
    if not isinstance(value, str):
        return value
    try:
        fixed = value.encode("cp1251").decode("utf-8")
        if "Р" in value or "С" in value:
            return fixed
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return value


def get_json(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "KovrovFuelMonitor/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": CHAT_ID,
        "text": message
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
        raise RuntimeError("Telegram не подтвердил отправку сообщения")


def main():
    stations = get_json(API_URL)

    if not isinstance(stations, list):
        raise RuntimeError("API вернул данные неожиданного формата")

    now = datetime.now(ZoneInfo("Europe/Moscow"))
    lines = [
        "⛽ НАЛИЧИЕ ТОПЛИВА — КОВРОВ",
        f"Сводка: {now:%d.%m.%Y %H:%M} (МСК)",
        f"Всего АЗС в ответе API: {len(stations)}",
        ""
    ]

    for station in stations:
        if not isinstance(station, dict):
            continue

        name = fix_text(station.get("name") or "АЗС без названия")
        address = fix_text(station.get("addr") or "")
        status = str(station.get("status") or "").lower()
        raw_fuels = fix_text(station.get("fuels_now") or "")

        fuels = []
        for item in raw_fuels.split(","):
            item = item.strip().upper()
            if item:
                fuel_name = FUEL_NAMES.get(item, item)
                if fuel_name not in fuels:
                    fuels.append(fuel_name)

        if status == "yes" and fuels:
            status_text = "🟢 Есть отметки о топливе"
            fuel_text = ", ".join(fuels)
        elif status == "no" or not fuels:
            status_text = "🔴 Нет отметок о наличии топлива"
            fuel_text = "Нет подтверждённых данных о марках топлива"
        else:
            status_text = "⚪ Наличие не подтверждено"
            fuel_text = ", ".join(fuels) if fuels else "Нет данных"

        lines.append(f"{status_text}")
        lines.append(f"⛽ {name}")

        if address:
            lines.append(f"📍 {address}")

        lines.append(f"Топливо: {fuel_text}")
        lines.append("")

    message = "\n".join(lines)
    chunks = []
    current = ""

    for line in message.split("\n"):
        candidate = current + ("\n" if current else "") + line
        if len(candidate) > 3500:
            chunks.append(current)
            current = line
        else:
            current = candidate

    if current:
        chunks.append(current)

    for chunk in chunks:
        send_telegram(chunk)

    print(f"Сводка отправлена. АЗС в ответе API: {len(stations)}")


if __name__ == "__main__":
    main()
