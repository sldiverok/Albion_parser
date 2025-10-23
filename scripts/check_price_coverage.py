import pandas as pd
import json
import os
from datetime import datetime

BASE = r"C:\Albion_parser"
PRICES_FILE = os.path.join(BASE, "items_prices_indexed.csv")
BUNDLES_FILE = os.path.join(BASE, "bundles_full_with_codes.json")
REPORT_FILE = os.path.join(BASE, "coverage_report.txt")

print("[info] Перевірка покриття цін...")

# --- Завантаження цін ---
try:
    df = pd.read_csv(PRICES_FILE)
except FileNotFoundError:
    print("[error] Не знайдено файл items_prices_indexed.csv")
    exit(1)

price_ids = set(df["item_id"].astype(str))
print(f"[data] Завантажено {len(price_ids)} унікальних товарів з цін.")

# --- Завантаження bundles ---
try:
    bundles = json.load(open(BUNDLES_FILE, encoding="utf-8"))
except FileNotFoundError:
    print("[error] Не знайдено файл bundles_full_with_codes.json")
    exit(1)

if isinstance(bundles, dict):
    bundle_items = {it["code"] for blist in bundles.values() for it in blist}
else:
    bundle_items = {it["code"] for b in bundles for it in b.get("items", [])}

print(f"[data] Завантажено {len(bundle_items)} унікальних кодів із наборів.")

# --- Порівняння ---
missing = sorted([x for x in bundle_items if x not in price_ids])
matched = len(bundle_items) - len(missing)
coverage_pct = round(matched / len(bundle_items) * 100, 2)

# --- Вивід ---
print(f"[result] Покриття: {coverage_pct:.2f}% ({matched}/{len(bundle_items)})")
if missing:
    print(f"[warn] Відсутні ціни для {len(missing)} предметів. Приклади:")
    print(missing[:10])
else:
    print("[ok] Усі товари мають ціни!")

# --- Лог ---
with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write(f"Звіт покриття цін – {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    f.write(f"Покриття: {coverage_pct:.2f}% ({matched}/{len(bundle_items)})\n\n")
    if missing:
        f.write("Відсутні товари:\n")
        for code in missing:
            f.write(f"- {code}\n")
print(f"[ok] Звіт збережено → {REPORT_FILE}")
