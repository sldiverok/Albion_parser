import csv
import argparse
from datetime import datetime

# Пріоритети
PRIORITY_CITIES = ["Fort Sterling", "Lymhurst", "Bridgewatch", "Martlock", "Thetford"]
VALID_QUALITIES = [3, 2, 1]  # Good, Excellent, Outstanding

parser = argparse.ArgumentParser()
parser.add_argument("--in", dest="infile", required=True)
parser.add_argument("--out", dest="outfile", required=True)
args = parser.parse_args()

rows = list(csv.DictReader(open(args.infile, encoding="utf-8")))
result = []
seen = {}

for r in rows:
    try:
        item_id = r["item_id"]
        city = r["city"]
        quality = int(r.get("quality", 0))
        price = int(r.get("sell_price_min", 0))
        date = r.get("sell_price_min_date", "")
    except Exception:
        continue

    # Пропускаємо 0 або низьку якість
    if price <= 0 or quality not in VALID_QUALITIES:
        continue

    key = item_id

    # Якщо товар уже є, обираємо кращу ціну за пріоритетом
    if key not in seen:
        seen[key] = r
    else:
        prev = seen[key]
        prev_city = prev["city"]
        prev_price = int(prev["sell_price_min"])

        # якщо нове місто має вищий пріоритет
        if PRIORITY_CITIES.index(city) < PRIORITY_CITIES.index(prev_city):
            seen[key] = r
        # або якщо те саме місто, але ціна нижча
        elif city == prev_city and price < prev_price:
            seen[key] = r

# Формуємо результат
result = list(seen.values())

with open(args.outfile, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(result)

print(f"[ok] saved {args.outfile}, rows={len(result)} (filtered from {len(rows)})")
print(f"  • Used quality filter: {VALID_QUALITIES}")
print(f"  • City priority: {', '.join(PRIORITY_CITIES)}")
