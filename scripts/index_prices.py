import pandas as pd
from datetime import datetime
import re
import os

# === Конфігурація ===
BASE = r"C:\Albion_parser"
INPUT_FILE = os.path.join(BASE, "items_prices_filtered.csv")
OUTPUT_FILE = os.path.join(BASE, "items_prices_indexed.csv")

print(f"[info] Loading {INPUT_FILE}...")

# === Зчитування CSV ===
try:
    df = pd.read_csv(INPUT_FILE)
except FileNotFoundError:
    print("[error] Файл items_prices_filtered.csv не знайдено.")
    exit(1)

# === Витяг tier та enchant з item_id ===
df["tier"] = df["item_id"].str.extract(r"T(\d)_")[0].astype(int)
df["enchant"] = df["item_id"].str.extract(r"@(\d)").fillna(0).astype(int)

# === Середня ціна ===
df["avg_price"] = df[["sell_price_min", "sell_price_max"]].mean(axis=1).astype(int)

# === Дата оновлення ===
df["last_update"] = datetime.now().strftime("%Y-%m-%d")

# === Сортування ===
df_sorted = df.sort_values(by=["item_id", "city", "quality", "enchant"])

# === Збереження ===
df_sorted.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print(f"[ok] Indexed {len(df_sorted)} records → {OUTPUT_FILE}")
