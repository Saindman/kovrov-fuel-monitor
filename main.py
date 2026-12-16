
from datetime import datetime

def make_report(stations):
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    lines = [
        f"⛽ БЕНЗИН — КОВРОВ",
        f"Сводка сформирована: {now}",
        ""
    ]

    if not stations:
        lines.append("Нет данных о заправках.")
        return "\n".join(lines)

    for station in stations:
        name = station.get("name", "АЗС без названия")
        status = station.get("status")
        fuels = station.get("fuels_now", "")
        prices = station.get("prices_now", {})

        if status == "yes" and fuels:
            lines.append(f"🟢 {name}")
            lines.append(f"Есть в отметках: {fuels}")
        elif status is None or status == "no":
            lines.append(f"🔴 {name}")
            lines.append("Наличие бензина не подтверждено")
        else:
            lines.append(f"⚪ {name}")
            lines.append("Статус неизвестен")

        if prices:
            for fuel, info in prices.items():
                if isinstance(info, dict) and "p" in info:
                    lines.append(f"  АИ-{fuel}: {info['p']} ₽")

        lines.append("")

    return "\n".join(lines)


# Тестовые данные — не актуальные сведения с сайта.
sample = [
    {
        "name": "Тестовая АЗС №1",
        "status": "yes",
        "fuels_now": "92,95",
        "prices_now": {
            "92": {"p": 66.95},
            "95": {"p": 72.20}
        }
    }
]

print(make_report(sample))
