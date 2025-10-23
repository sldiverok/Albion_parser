import os
import re
import pandas as pd
from bs4 import BeautifulSoup

# === Налаштування ===
HTML_DIR = "out_html_europe"
PRICES_CSV = "items_prices_filtered.csv"

# === Завантаження цін ===
prices = pd.read_csv(PRICES_CSV)
available_items = set(prices["item_id"].astype(str).unique())

print(f"[ok] loaded prices: {len(available_items)} unique item_ids")

# === Функція для вилучення кодів з HTML ===
def extract_item_ids(html_path):
    with open(html_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")
    ids = []
    for img in soup.find_all("img"):
        src = img.get("src", "")
        match = re.search(r"T\d_[A-Z0-9_@]+", src)
        if match:
            ids.append(match.group(0))
    return ids

# === Аналіз ===
results = []
missing = set()

for fname in sorted(os.listdir(HTML_DIR)):
    if not fname.endswith(".html"):
        continue

    path = os.path.join(HTML_DIR, fname)
    item_ids = extract_item_ids(path)
    found = sum(1 for i in item_ids if i in available_items)
    total = len(item_ids)
    pct = round(100 * found / total, 1) if total > 0 else 0

    results.append((fname, found, total, pct))

    for i in item_ids:
        if i not in available_items:
            missing.add(i)

# === Вивід результатів ===
print("\n=== Coverage by bundle ===")
for fname, found, total, pct in results:
    print(f"{fname:60s}  {found}/{total}  ({pct}%)")

print("\n=== Missing item_ids (not in price list) ===")
for m in sorted(missing):
    print(m)

print(f"\n[done] total HTML files checked: {len(results)}")
