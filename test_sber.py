
import re
import urllib.request
from urllib.parse import urljoin

url = "https://sberazs.ru/"

request = urllib.request.Request(
    url,
    headers={"User-Agent": "Mozilla/5.0"}
)

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")

    print("Размер HTML:", len(html))

    # Ищем подключаемые JavaScript-файлы
    scripts = re.findall(
        r'<script\b[^>]*\bsrc=["\']([^"\']+)',
        html,
        re.IGNORECASE
    )

    print("\n=== JAVASCRIPT-ФАЙЛЫ ===")
    for item in scripts[:40]:
        print(urljoin(url, item))

    # Ищем возможные адреса API и связанные с АЗС слова
    patterns = [
        r'https?://[^"\'\s<>]+',
        r'[^"\'\s<>]{0,100}(?:api|graphql|station|fuel|АЗС|бензин)[^"\'\s<>]{0,150}'
    ]

    print("\n=== ВОЗМОЖНЫЕ API-АДРЕСА ===")
    found = set()

    for pattern in patterns:
        for item in re.findall(pattern, html, re.IGNORECASE):
            if re.search(
                r'api|graphql|station|fuel|АЗС|бензин',
                item,
                re.IGNORECASE
            ):
                item = item[:250]
                if item not in found:
                    found.add(item)
                    print(item)
                    if len(found) >= 100:
                        break
        if len(found) >= 100:
            break

except Exception as error:
    print("ОШИБКА:", repr(error))
