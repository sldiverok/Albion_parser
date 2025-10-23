import os, shutil

ICONS_DIR = r"C:\Albion_parser\icons"

for f in os.listdir(ICONS_DIR):
    if not f.endswith(".png") or '@' not in f:
        continue
    base = f.split('@')[0]
    src = os.path.join(ICONS_DIR, f"{base}@1.png")
    for q in [1, 2, 3]:
        target = os.path.join(ICONS_DIR, f"{base}@{q}.png")
        if not os.path.exists(target) and os.path.exists(src):
            shutil.copy(src, target)
            print("[copy]", os.path.basename(target))
