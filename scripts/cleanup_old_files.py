import os
import shutil

# Базовий шлях
BASE = r"C:\Albion_parser"
LOG_FILE = os.path.join(BASE, "cleanup_log.txt")

# Списки для видалення
FILES_TO_DELETE = [
    "items_prices_test.csv", "priceindex_extra.csv", "priceindex_full.csv",
    "priceindex_merged.csv", "priceindex_multi.csv",
    "mini_bundles_summary.csv", "icons_audit.csv", "icons_missing.csv",
    "missing_icons_log.txt", "missing_icons_report.txt",
    "bundles_test.json", "bundles_clean.json", "mini_bundles.json",
    "audit_bundles.csv", "audit_bundle_html_coverage.py",
    "audit_icons.py", "cleanup_bundles.py", "make_bundles_summary.py"
]

FOLDERS_TO_DELETE = [
    "archive", "logs"
]

def safe_remove(path):
    """Безпечне видалення файлу або папки."""
    try:
        if os.path.isfile(path):
            os.remove(path)
            print(f"[ok] deleted file: {path}")
            return f"file: {path}"
        elif os.path.isdir(path):
            shutil.rmtree(path)
            print(f"[ok] deleted folder: {path}")
            return f"folder: {path}"
    except Exception as e:
        print(f"[err] {path}: {e}")
        return f"error: {path} - {e}"

def main():
    log_entries = []

    # Видалення файлів
    for fname in FILES_TO_DELETE:
        fpath = os.path.join(BASE, fname)
        if os.path.exists(fpath):
            log_entries.append(safe_remove(fpath))

    # Видалення тек
    for folder in FOLDERS_TO_DELETE:
        fpath = os.path.join(BASE, folder)
        if os.path.exists(fpath):
            log_entries.append(safe_remove(fpath))

    # Лог
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        for entry in log_entries:
            f.write(entry + "\n")
    print(f"\n[done] Cleanup complete. Log saved to {LOG_FILE}")

if __name__ == "__main__":
    main()
