import os
import time
import shutil
from datetime import datetime

BASE = r"C:\Albion_parser\scripts"
LOG = os.path.join(BASE, "scripts_cleanup_log.txt")

# Орієнтир — усе старше за цю дату вважається застарілим
CUTOFF_DATE = datetime(2025, 10, 5, 18, 0, 0).timestamp()

KEEP_FILES = {
    "cleanup_old_files.py",
    "fetch_missing_icons.py",
    "audit_bundle_html_coverage.py",
    "add_codes_to_bundles.py",
    "convert_bundles_to_dict.py",
    "generate_html_final.py",
    "build_bundles_full_final.py",
    "fetch_priceindex.py",
    "albion_parser_v2.py",
    "filter_prices.py",
    "fill_missing_icons.py",
    "verify_icons.py",
    "patch_bundles_path.py"
}

def is_old_or_duplicate(fname, fpath):
    if fname in KEEP_FILES:
        return False
    if fname.lower().endswith((".bak", ".bak2", ".txt")):
        return True
    if any(x in fname.lower() for x in ["_test", "_fix", "_vip", "_from_sources", "_v2"]):
        return True
    mtime = os.path.getmtime(fpath)
    return mtime < CUTOFF_DATE

def main():
    log = []
    print(f"[info] Cleaning scripts folder: {BASE}")
    for fname in os.listdir(BASE):
        fpath = os.path.join(BASE, fname)
        if os.path.isfile(fpath) and is_old_or_duplicate(fname, fpath):
            try:
                os.remove(fpath)
                print(f"[ok] deleted {fname}")
                log.append(f"deleted: {fname}")
            except Exception as e:
                print(f"[err] {fname}: {e}")
                log.append(f"error: {fname} -> {e}")
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print(f"\n[done] Cleanup complete. Log saved to {LOG}")

if __name__ == "__main__":
    main()
