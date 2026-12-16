
import os
import json
import urllib.request
from datetime import datetime

def send_telegram(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    chat_id = os.environ["TELEGRAM_CHAT_ID"].strip()

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": text
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read())

    if not result.get("ok"):
        raise RuntimeError("Telegram не подтвердил отправку сообщения.")

message = (
    "⛽ БЕНЗИН — КОВРОВ\n\n"
    "Тестовое сообщение успешно отправлено!\n"
    "Следующий этап — подключение данных о наличии топлива на АЗС.\n"
    f"Время проверки: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
)

send_telegram(message)
print("Тестовое сообщение отправлено.")
