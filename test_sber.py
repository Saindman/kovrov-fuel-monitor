
import re
import urllib.request

files = [
    "https://d-assets.2gis.ru/app.2c3af3c0a6ce6543ee8b.js",
    "https://d-assets.2gis.ru/core.19b4d9ceeba469024382.js",
]

for url in files:
    print("\n" + "=" * 50)
    print("ФАЙЛ:", url)

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(req, timeout=40) as response:
            js = response.read().decode("utf-8", errors="replace")

        print("Размер:", len(js))

        patterns = [
            r".{0,180}benzin\.api\.2gis\.ru.{0,300}",
            r".{0,150}(?:fuel|petrol|gasoline|fuelmap).{0,250}",
        ]

        found = set()

        for pattern in patterns:
            for match in re.finditer(pattern, js, re.IGNORECASE):
                fragment = match.group(0)
                if fragment not in found:
                    found.add(fragment)
                    print("\n", fragment[:500])
                    if len(found) >= 25:
                        break
            if len(found) >= 25:
                break

        if not found:
            print("Совпадений не найдено.")

    except Exception as error:
        print("ОШИБКА:", repr(error))
