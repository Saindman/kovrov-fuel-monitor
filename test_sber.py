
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
        "Accept": "application/json, text/plain, */*",
    },
)

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8", errors="replace")

        print("HTTP:", response.status)
        print("Content-Type:", response.headers.get("Content-Type"))
        print("Длина ответа:", len(body))
        print("\nНачало ответа сервера:")
        print(repr(body[:2500]))

except Exception as error:
    print("ОШИБКА:", repr(error))
