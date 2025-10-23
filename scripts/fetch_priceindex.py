import requests
import csv
import time
import argparse
import urllib3

# === Вимикаємо попередження SSL (для Asia fallback) ===
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# === Аргументи командного рядка ===
parser = argparse.ArgumentParser(description="Fetch Albion Online price data by region")
parser.add_argument("--server", required=True, choices=["europe", "asia", "america"])
parser.add_argument("--out", required=True)
args = parser.parse_args()

SERVER = args.server
OUTPUT_FILE = args.out

# === Джерело кодів ===
INPUT_FILE = "items_bundles_full.csv"
CITIES = ["Bridgewatch", "Martlock", "Fort Sterling", "Lymhurst", "Thetford"]

print(f"[info] Fetching Albion prices for {SERVER.upper()} server...")
print("[info] Starting enhanced batch fetch with enchants @1–@3...")

# === Завантаження кодів предметів (пропускаємо заголовок) ===
codes = []
with open(INPUT_FILE, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or line.lower().startswith("code"):
            continue
        code = line.split(",")[0].strip()
        if code:
            codes.append(code)

print(f"[ok] Loaded {len(codes)} item codes")

batch_size = 10
all_rows = []

# === Правильні API-ендпоінти для регіонів ===
if SERVER == "asia":
    BASE_URL = "https://east.albion-online-data.com/api/v2/stats/prices/"
elif SERVER == "america":
    BASE_URL = "https://west.albion-online-data.com/api/v2/stats/prices/"
else:  # Europe
    BASE_URL = "https://europe.albion-online-data.com/api/v2/stats/prices/"

VERIFY_SSL = True

print(f"[info] Using BASE_URL={BASE_URL}")

# === Основний цикл завантаження ===
for start in range(0, len(codes), batch_size):
    batch = codes[start:start + batch_size]
    print(f"\n[batch] {batch[0]} .. {batch[-1]}")

    # Додаємо енчанти @1–@3
    batch_with_enchants = []
    for c in batch:
        batch_with_enchants.append(c)
        for e in [1, 2, 3]:
            batch_with_enchants.append(f"{c}@{e}")

    items_str = ",".join(batch_with_enchants)

    for city in CITIES:
        url = f"{BASE_URL}{items_str}?locations={city}"
        ok = False
        for attempt in range(3):
            try:
                resp = requests.get(url, verify=VERIFY_SSL, timeout=30)
                if resp.status_code == 404:
                    print(f"[warn] No data for {city} batch ({batch[0]}..{batch[-1]}) — skipping.")
                    ok = True
                    break
                if resp.status_code == 429:
                    print("[wait] 429 Too Many Requests → sleep 15s")
                    time.sleep(15)
                    continue
                resp.raise_for_status()
                data = resp.json()

                if not data:
                    print(f"[skip] Empty data for {city} batch {batch[0]}..{batch[-1]}")
                    ok = True
                    break

                for d in data:
                    all_rows.append([
                        d.get("item_id", ""),
                        d.get("city", ""),
                        d.get("quality", ""),
                        d.get("sell_price_min", 0),
                        d.get("sell_price_max", 0),
                        d.get("sell_price_min_date", ""),
                        d.get("sell_price_max_date", ""),
                        d.get("buy_price_min", 0),
                        d.get("buy_price_max", 0),
                        d.get("buy_price_min_date", ""),
                        d.get("buy_price_max_date", "")
                    ])
                print(f"[ok] {city} batch {batch[0]}..{batch[-1]} ({len(data)} records)")
                ok = True
                break
            except Exception as e:
                print(f"[err] {city}: {e}")
                time.sleep(5)
        if not ok:
            print(f"[fail] {city}: {batch[0]}..{batch[-1]}")
        time.sleep(2)

# === Запис результатів у CSV ===
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "item_id", "city", "quality",
        "sell_price_min", "sell_price_max",
        "sell_price_min_date", "sell_price_max_date",
        "buy_price_min", "buy_price_max",
        "buy_price_min_date", "buy_price_max_date"
    ])
    writer.writerows(all_rows)

print(f"\n[done] Saved {len(all_rows)} rows → {OUTPUT_FILE}")
print("[info] ✅ Completed successfully.")
