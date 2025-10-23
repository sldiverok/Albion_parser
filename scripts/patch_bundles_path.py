import os

SCRIPTS_DIR = os.path.dirname(__file__)
TARGET = "bundles.json"
REPLACEMENT = "bundles_clean.json"

def patch_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if TARGET not in content:
        return False
    backup = path + ".bak"
    with open(backup, 'w', encoding='utf-8') as f:
        f.write(content)
    new_content = content.replace(TARGET, REPLACEMENT)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    return True

def main():
    patched = []
    for fname in os.listdir(SCRIPTS_DIR):
        if not fname.endswith(".py"):
            continue
        path = os.path.join(SCRIPTS_DIR, fname)
        if fname == "patch_bundles_path.py":
            continue
        if patch_file(path):
            patched.append(fname)
    print("✅ Patched files:")
    for p in patched:
        print(" -", p)
    if not patched:
        print("No files contained 'bundles.json'.")

if __name__ == "__main__":
    main()
