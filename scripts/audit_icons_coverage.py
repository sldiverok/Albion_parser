import os, json

ICONS_DIR = r"C:\Albion_parser\icons"
BUNDLES_FILE = r"C:\Albion_parser\bundles_full.json"

print("[info] Перевірка іконок...")
missing = []
partial = []
found = 0

# Читаємо бандли
with open(BUNDLES_FILE, "r", encoding="utf-8") as f:
    bundles = json.load(f)

# Збираємо всі item_id
item_ids = set()
for bundle in bundles:
    for item in bundle.get("items", []):
        code = item.get("code") or item.get("item_id")
        if code:
            item_ids.add(code.split("@")[0])  # базова частина без enchant

# Перевіряємо файли у icons/
for item_id in sorted(item_ids):
    icon_variants = [f"{item_id}@{i}.png" for i in (3, 2, 1)]
    found_icons = [os.path.exists(os.path.join(ICONS_DIR, f)) for f in icon_variants]

    if any(found_icons):
        found += 1
        if not all(found_icons):
            partial.append(item_id)
    else:
        missing.append(item_id)

# Підсумки
print(f"[ok] Знайдено повністю: {found - len(partial)}")
print(f"[warn] Частково (є не всі рівні): {len(partial)}")
print(f"[err] Відсутні: {len(missing)}")

if partial:
    print("\n⚠️ Частково знайдені:")
    for x in partial[:20]:
        print("  ", x)

if missing:
    print("\n❌ Відсутні іконки:")
    for x in missing[:20]:
        print("  ", x)

# Звіт у файл
with open("icons_audit.txt", "w", encoding="utf-8") as out:
    out.write("=== AUDIT ICONS ===\n\n")
    out.write(f"Total bundles: {len(bundles)}\n")
    out.write(f"Unique items: {len(item_ids)}\n\n")
    out.write(f"Full: {found - len(partial)}\n")
    out.write(f"Partial: {len(partial)}\n")
    out.write(f"Missing: {len(missing)}\n\n")

    out.write("\n--- PARTIAL ---\n")
    out.write("\n".join(partial))
    out.write("\n\n--- MISSING ---\n")
    out.write("\n".join(missing))

print("\n[done] Результат збережено у icons_audit.txt")
