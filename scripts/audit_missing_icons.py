import os
import re

HTML_DIR = r"C:\Albion_parser\out_html_europe"
ICONS_DIR = r"C:\Albion_parser\icons"

# Збираємо всі існуючі іконки
available_icons = {f.lower() for f in os.listdir(ICONS_DIR) if f.lower().endswith(".png")}

missing = set()

# Перевіряємо всі html-файли
for root, _, files in os.walk(HTML_DIR):
    for file in files:
        if file.endswith(".html"):
            path = os.path.join(root, file)
            with open(path, encoding="utf-8") as f:
                content = f.read()
                # Знаходимо всі іконки
                matches = re.findall(r"icons/([^']+\.png)", content)
                for icon in matches:
                    if icon.lower() not in available_icons:
                        missing.add(icon)

# Результати
if missing:
    print("[WARN] Відсутні іконки:")
    for m in sorted(missing):
        print(" ", m)
    print(f"\nВсього відсутніх: {len(missing)}")
else:
    print("[ok] Усі іконки знайдено.")
