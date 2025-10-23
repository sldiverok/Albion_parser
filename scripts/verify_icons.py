import os, json, csv, urllib.request

ICONS_DIR = r"C:\Albion_parser\icons"
BUNDLES_FILE = r"C:\Albion_parser\bundles_clean.json"
OUT_CSV = r"C:\Albion_parser\icons_missing.csv"
BASE_URL = "https://render.albiononline.com/v1/item/{}.png"

def download_icon(code_with_suffix):
    """Скачати іконку з офіційного рендера Albion"""
    url = BASE_URL.format(code_with_suffix)
    dest = os.path.join(ICONS_DIR, f"{code_with_suffix}.png")
    try:
        urllib.request.urlretrieve(url, dest)
        return True
    except Exception as e:
        print(f"[err] {code_with_suffix}: {e}")
        return False

def main():
    with open(BUNDLES_FILE, encoding="utf-8") as f:
        bundles = json.load(f)

    if isinstance(bundles, dict) and "bundles" in bundles:
        bundles = bundles["bundles"]

    unique_codes = set()
    for b in bundles:
        for item in b.get("items", []):
            unique_codes.add(item["code"])

    rows = []
    missing_total = 0

    for code in sorted(unique_codes):
        for q in ["@1", "@2", "@3"]:
            # якщо код вже має суфікс якості → використовуємо як є
            if "@" in code:
                code_q = code
                fname = f"{code}.png"
            else:
                code_q = f"{code}{q}"
                fname = f"{code_q}.png"

            path = os.path.join(ICONS_DIR, fname)
            if os.path.exists(path):
                rows.append((code_q, q, "✅ found"))
            else:
                ok = download_icon(code_q)
                if ok:
                    rows.append((code_q, q, "⬇️ downloaded"))
                else:
                    rows.append((code_q, q, "❌ missing"))
                    missing_total += 1

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_code", "quality", "status"])
        w.writerows(rows)

    print(f"[ok] saved {OUT_CSV}, unique_items={len(unique_codes)}, checked={len(unique_codes)*3}, missing={missing_total}")

if __name__ == "__main__":
    main()
