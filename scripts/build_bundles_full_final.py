import pandas as pd
import json
from difflib import get_close_matches
from pathlib import Path

# === CONFIG ===
BUNDLES_XLSX = "Albion_bundles.xlsx"
ITEMS_CSV = "items_bundles_full.csv"
OUT_JSON = "bundles_full_final.json"

# === LOAD DATA ===
print("[init] loading data...")
items_df = pd.read_csv(ITEMS_CSV)
bundles_df = pd.read_excel(BUNDLES_XLSX, sheet_name=0)

items_map = {str(v).strip(): str(k).strip() for k, v in zip(items_df["code"], items_df["name"])}
all_item_names = list(items_map.keys())

def normalize_name(name: str) -> str:
    """Fix typos and normalize naming"""
    if not isinstance(name, str):
        return ""
    name = name.strip()
    if name.startswith("lder's"):
        name = "E" + name
    if name.endswith("Jacke"):
        name = name + "t"
    if name.endswith("Sandals"):
        name = name
    return name

def find_code(name: str):
    name = normalize_name(name)
    if name in items_map:
        return items_map[name]
    match = get_close_matches(name, all_item_names, n=1, cutoff=0.85)
    if match:
        return items_map[match[0]]
    return None

bundles = []
missing = []

for _, row in bundles_df.iterrows():
    bundle_name = str(row.iloc[0]).strip()
    items_text = str(row.iloc[1]).strip()
    bundle_code = bundle_name.upper().replace(" ", "_").replace("&", "AND").replace("-", "_")
    bundle_items = []
    if not items_text or items_text.lower() == "nan":
        continue
    for line in items_text.splitlines():
        line = line.strip()
        if not line:
            continue
        code = find_code(line)
        if not code:
            missing.append(line)
        bundle_items.append({"code": code or "MISSING", "name": line})
    bundles.append({
        "bundle_code": bundle_code,
        "name": bundle_name,
        "items": bundle_items
    })
    print(f"[ok] {bundle_name} -> {len(bundle_items)} items")

# === SAVE RESULT ===
out_path = Path(OUT_JSON)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(bundles, f, ensure_ascii=False, indent=2)

print(f"\n[done] saved {len(bundles)} bundles → {OUT_JSON}")
if missing:
    uniq_missing = sorted(set(missing))
    print(f"[warn] missing {len(uniq_missing)} items:")
    for m in uniq_missing:
        print(" -", m)
else:
    print("[ok] all item names matched successfully.")
