import os
import requests

# === CONFIG ===
ICON_DIR = "icons"
MISSING_CODES = [
    "T8_2H_AXE_AVALON",
    "T8_2H_CLAYMORE",
    "T8_2H_CROSSBOW_CANNON_AVALON",
    "T8_2H_DUALSWORD",
    "T8_2H_KNUCKLES_SET3",
    "T8_2H_REPEATINGCROSSBOW_UNDEAD",
    "T8_2H_SCYTHE_HELL",
    "T8_2H_SHAPESHIFTER_SET3",
    "T8_ARMOR_CLOTH_AVALON",
    "T8_ARMOR_CLOTH_KEEPER",
    "T8_ARMOR_CLOTH_MORGANA",
    "T8_ARMOR_GATHERER_FIBER",
    "T8_ARMOR_GATHERER_WOOD",
    "T8_ARMOR_PLATE_FEY",
    "T8_CAPEITEM_AVALON",
    "T8_HEAD_GATHERER_WOOD",
    "T8_HEAD_LEATHER_FEY",
    "T8_HEAD_PLATE_HELL",
    "T8_MAIN_CURSEDSTAFF_AVALON",
    "T8_MAIN_CURSEDSTAFF_CRYSTAL",
    "T8_SHOES_GATHERER_WOOD",
    "T8_SHOES_LEATHER_SET2",
    "T8_SHOES_PLATE_GATHERER_STONE",
]

CDN_URL = "https://render.albiononline.com/v1/item/{}.png"
LOG_FILE = "missing_icons_log.txt"

# === MAIN ===
if not os.path.exists(ICON_DIR):
    os.makedirs(ICON_DIR)

log_lines = []
for code in MISSING_CODES:
    path = os.path.join(ICON_DIR, f"{code}.png")
    if os.path.exists(path):
        print(f"[skip] {code} already exists")
        continue

    url = CDN_URL.format(code)
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200 and len(r.content) > 500:
            with open(path, "wb") as f:
                f.write(r.content)
            msg = f"[ok] saved {path}"
            print(msg)
            log_lines.append(msg)
        else:
            msg = f"[err] {code} → not found ({r.status_code})"
            print(msg)
            log_lines.append(msg)
    except Exception as e:
        msg = f"[fail] {code}: {e}"
        print(msg)
        log_lines.append(msg)

# === SAVE LOG ===
with open(LOG_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines))

print(f"\n[done] total checked={len(MISSING_CODES)} | log → {LOG_FILE}")
