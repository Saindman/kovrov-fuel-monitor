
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
    """Исправляет распространённую ошибку кодировки кириллицы."""
    if not isinstance(value, str):
        return value

    if "Р" in value or "С" in value:
        try:
            fixed = value.encode("cp1251").decode("utf-8")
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
        ""
    ]

    count = 0

    for station in stations:
        if not isinstance(station, dict):
            continue

        status = str(station.get("status", "")).lower()
        if status != "yes":
            continue

        raw_fuels = fix_text(station.get("fuels_now") or "")
        fuels = []

        for item in raw_fuels.split(","):
            item = item.strip().upper()
            if not item:
                continue

            name = FUEL_NAMES.get(item)
            if name and name not in fuels:
                fuels.append(name)

        if not fuels:
            continue

        name = fix_text(station.get("name") or "АЗС без названия")
        address = fix_text(station.get("addr") or "")

        lines.append(f"🟢 {name}")
        if address:
            lines.append(f"📍 {address}")
        lines.append("Есть в отметках: " + ", ".join(fuels))
        lines.append("")

        count += 1

    if count == 0:
        lines.extend([
            "Нет АЗС с подтверждённым статусом и распознанными",
            "видами топлива в полученном ответе API.",
            "Это не означает, что топлива нигде нет."
        ])

    message = "\n".join(lines)

    # Разбиваем длинные сводки на сообщения Telegram.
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

    print(f"Сводка отправлена. АЗС в сводке: {count}")


if __name__ == "__main__":
    main()
