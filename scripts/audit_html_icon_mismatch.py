import os
import re

HTML_DIR = r"C:\Albion_parser\out_html_europe"
REPORT = "icon_mismatch_report.txt"

pattern_row = re.compile(
    r"<img src='icons/(?P<icon>[^']+)'[^>]*>\s*</td><td>(?P<name>[^<]+)</td>"
)

mismatches = []

for fname in os.listdir(HTML_DIR):
    if not fname.endswith(".html"):
        continue
    path = os.path.join(HTML_DIR, fname)
    text = open(path, encoding="utf-8").read()

    for m in pattern_row.finditer(text):
        icon = m.group("icon")
        name = m.group("name")

        # шукаємо @X у назві та у шляху
        name_match = re.search(r"@(\d)", name)
        icon_match = re.search(r"@(\d)", icon)

        name_ench = name_match.group(1) if name_match else "-"
        icon_ench = icon_match.group(1) if icon_match else "-"

        if name_ench != icon_ench:
            mismatches.append(
                f"{fname}: {name.strip()} → icon={icon} (name@{name_ench}, icon@{icon_ench})"
            )

# Збереження результатів
with open(REPORT, "w", encoding="utf-8") as f:
    if mismatches:
        f.write("=== ICON MISMATCH REPORT ===\n\n")
        for line in mismatches:
            f.write(line + "\n")
        f.write(f"\nTotal mismatches: {len(mismatches)}\n")
    else:
        f.write("[ok] No mismatches found.\n")

print(f"[done] Перевірено {len(os.listdir(HTML_DIR))} файлів.")
print(f"[!] Виявлено {len(mismatches)} розбіжностей.")
print(f"Результат збережено у {REPORT}")
