import json
import csv
import os

BUNDLES_SRC = "bundles_full.json"
NAME_MAP = "name_map_filled.csv"   # файл з двома колонками: code,name
OUT = "bundles_full_with_codes.json"

def load_name_map():
    mapping = {}
    if not os.path.exists(NAME_MAP):
        print(f"[warn] {NAME_MAP} not found, створюємо порожню мапу")
        return mapping
    with open(NAME_MAP, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("name") or row.get("item_name")
            code = row.get("code") or row.get("item_id")
            if name and code:
                mapping[name.strip()] = code.strip()
    print(f"[ok] завантажено {len(mapping)} назв із name_map_filled.csv")
    return mapping

def main():
    if not os.path.exists(BUNDLES_SRC):
        print(f"[err] {BUNDLES_SRC} not знайдено")
        return

    with open(BUNDLES_SRC, encoding="utf-8") as f:
        bundles = json.load(f)

    name_map = load_name_map()
    enriched = []

    for b in bundles:
        items_out = []
        for name in b["items"]:
            code = name_map.get(name.strip())
            if not code:
                print(f"[miss] {name}")
            items_out.append({
                "name": name,
                "code": code or "UNKNOWN"
            })
        enriched.append({
            "bundle_code": b["bundle_code"],
            "bundle_name": b["bundle_name"],
            "items": items_out
        })

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)

    print(f"[ok] saved {OUT}, bundles={len(enriched)}")

if __name__ == "__main__":
    main()
