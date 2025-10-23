import json
from pathlib import Path

# === SETTINGS ===
SRC = Path("bundles_full.json")
OUT = Path("bundles_full_fixed.json")

# === LOAD ===
with open(SRC, encoding="utf-8") as f:
    bundles = json.load(f)

fixed = 0
for i, b in enumerate(bundles, start=1):
    if "name" not in b or not b["name"]:
        # спробуємо витягти назву з першого предмета
        first = ""
        try:
            first = b["items"][0].get("name") or b["items"][0].get("code", "")
        except Exception:
            pass
        # робимо чисту коротку назву
        if first:
            base = first.replace("Elder's ", "").replace(" ", "_").lower()
            b["name"] = f"{base}_build"
        else:
            b["name"] = f"bundle_{i:03d}"
        fixed += 1

# === SAVE ===
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(bundles, f, ensure_ascii=False, indent=2)

print(f"[ok] fixed {fixed} bundles without names → {OUT}")
