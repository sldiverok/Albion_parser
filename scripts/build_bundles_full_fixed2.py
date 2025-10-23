import pandas as pd
import json
import unicodedata

# === CONFIG ===
xlsx_file = "Albion_bundles.xlsx"
map_file = "items_bundles_full.csv"
out_file = "bundles_full_fixed.json"

# === Normalization helper ===
def normalize_name(s):
    if not isinstance(s, str):
        return ""
    s = s.strip()
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")
    s = s.replace("–", "-").replace("—", "-")
    return s.lower().strip()

# === Load item map ===
map_df = pd.read_csv(map_file)
name_to_code = {normalize_name(row["name"]): row["code"] for _, row in map_df.iterrows()}
print(f"[info] loaded {len(name_to_code)} name→code pairs")

# === Load bundles ===
df = pd.read_excel(xlsx_file, sheet_name=0)
print(f"[info] loaded {len(df)} bundles from {xlsx_file}")

bundles = []
warns = []

for i, row in df.iterrows():
    bundle_name = str(row.iloc[0]).strip()
    items_raw = str(row.iloc[1]).strip()
    items = [x.strip() for x in items_raw.split("\n") if x.strip()]

    bundle = {"bundle_code": bundle_name.upper().replace(" ", "_").replace("&", "AND"),
              "name": bundle_name,
              "items": []}

    for item in items:
        norm = normalize_name(item)
        code = name_to_code.get(norm)
        if not code:
            warns.append(item)
            code = None
        bundle["items"].append({"code": code or "???", "name": item})

    print(f"[{ 'ok' if all(x['code'] != '???' for x in bundle['items']) else 'warn' }] {bundle_name} -> {len(items)} items")
    bundles.append(bundle)

# === Save result ===
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(bundles, f, ensure_ascii=False, indent=2)

print(f"\n[done] saved {len(bundles)} bundles → {out_file}")
if warns:
    print(f"[warn] not matched items: {len(warns)} (examples: {warns[:5]})")
