import json
import os

SRC = "bundles.json"            # вхідний файл
OUT = "bundles_fixed.json"      # вихідний файл

def main():
    if not os.path.exists(SRC):
        print(f"[err] {SRC} not found.")
        return

    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        print(f"[ok] {SRC} already dict-format, nothing to do.")
        return

    if not isinstance(data, list):
        print(f"[err] Unknown format in {SRC}: expected list of bundles.")
        return

    result = {}
    for bundle in data:
        bundle_code = bundle.get("bundle_code") or bundle.get("name")
        items = bundle.get("items", [])
        item_codes = [i.get("code") for i in items if "code" in i]

        if bundle_code and item_codes:
            result[bundle_code] = item_codes
        else:
            print(f"[warn] skipped bundle: {bundle.get('name')}")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"[ok] saved {OUT}, bundles={len(result)}")

if __name__ == "__main__":
    main()
