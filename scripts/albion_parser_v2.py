import requests
import json
import csv
import os
from datetime import datetime

API_URL = "https://west.albion-online-data.com/api/v2/stats/prices/{items}?locations={cities}&qualities={qualities}"
CITIES = ["Bridgewatch", "Martlock", "Lymhurst", "Fort Sterling", "Thetford"]
QUALITIES = [1, 2, 3, 4, 5]

def fetch_prices(item_ids):
    """Отримує ціни з API Albion для списку item_id"""
    results = []
    for city in CITIES:
        for quality in QUALITIES:
            ids_str = ",".join(item_ids)
            url = API_URL.format(items=ids_str, cities=city, qualities=quality)
            try:
                r = requests.get(url, timeout=20)
                if r.status_code == 200:
                    data = r.json()
                    for d in data:
                        d["city"] = city
                        d["quality"] = quality
                        results.append(d)
                else:
                    print(f"[warn] {city} q{quality} → HTTP {r.status_code}")
            except Exception as e:
                print(f"[err] API {city} q{quality}: {e}")
    return results

def save_priceindex(data, filename):
    """Зберігає зібрані ціни у CSV"""
    if not data:
        print("[warn] Немає даних для запису.")
        return

    keys = [
        "item_id", "city", "quality",
        "sell_price_min", "sell_price_max",
        "sell_price_min_date", "sell_price_max_date",
        "buy_price_min", "buy_price_max",
        "buy_price_min_date", "buy_price_max_date"
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for d in data:
            row = {k: d.get(k, "") for k in keys}
            writer.writerow(row)
    print(f"[ok] Saved price index → {filename}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Albion Parser v2 (JSON bundles format)")
    parser.add_argument("--priceindex", required=True, help="CSV файл для збереження цін")
    parser.add_argument("--bundles", required=True, help="JSON з наборами")
    parser.add_argument("--out", required=True, help="Папка для збереження результатів")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    # --- 1. Завантажуємо bundles ---
    with open(args.bundles, encoding="utf-8") as f:
        bundles = json.load(f)

    if isinstance(bundles, dict):
        # старий формат
        bundle_list = [{"name": k, "items": v} for k, v in bundles.items()]
    else:
        # новий формат (list)
        bundle_list = bundles

    print(f"[info] Loaded {len(bundle_list)} bundles")

    # --- 2. Збираємо унікальні item_id ---
    item_ids = set()
    for bundle in bundle_list:
        for it in bundle.get("items", []):
            code = it.get("code")
            if code:
                item_ids.add(code)
    print(f"[info] Unique item_id to fetch: {len(item_ids)}")

    # --- 3. Отримуємо ціни з API ---
    data = fetch_prices(sorted(item_ids))
    print(f"[ok] Received {len(data)} records from API")

    # --- 4. Зберігаємо CSV ---
    save_priceindex(data, args.priceindex)

    # --- 5. Додаткове збереження у підпапці out/ ---
    out_prices = os.path.join(args.out, "items_prices.csv")
    save_priceindex(data, out_prices)
    print(f"[ok] Saved item prices → {out_prices}")

    # --- 6. Звіт ---
    print(f"[done] Albion Parser v2 завершив роботу: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
