import os
import json
import pandas as pd

# === CONFIG ===
BUNDLES_FILE = r"C:\Albion_parser\bundles_full.json"
PRICES_FILE = r"C:\Albion_parser\items_prices_filtered.csv"
ICONS_DIR = r"C:\Albion_parser\icons"
OUT_DIR = r"C:\Albion_parser\out_html_europe"
MARKUP_PERCENT = 25

# === HELPERS ===
def icon_path(item_code):
    """Повертає шлях до точної іконки, якщо вона існує"""
    base, *ench = item_code.split("@")
    ench_level = ench[0] if ench else "0"
    icon_name = f"{base}@{ench_level}.png"
    path = os.path.join(ICONS_DIR, icon_name)
    return f"icons/{icon_name}" if os.path.exists(path) else None

def price_lookup(df, item_code):
    row = df[df["item_id"] == item_code]
    if row.empty:
        return None
    r = row.iloc[0]
    return {
        "city": r.get("city", ""),
        "price": int(r.get("sell_price_min", 0)),
        "quality": int(r.get("quality", 0)),
    }

def quality_text(q):
    return {1: "Q1", 2: "Q2", 3: "Q3"}.get(q, "–")

def format_price(n):
    return f"{n:,.0f}".replace(",", " ")

# === MAIN ===
print("[info] Loading data...")
bundles = json.load(open(BUNDLES_FILE, encoding="utf-8"))
df = pd.read_csv(PRICES_FILE)
os.makedirs(OUT_DIR, exist_ok=True)

for bundle in bundles:
    name = bundle.get("name", "Unnamed Bundle")
    html = [
        "<html><head><meta charset='utf-8'>",
        f"<title>{name} — Albion Online Build</title></head>",
        "<body style='background:#fafafa;margin:20px;'>",
        "<div style='background:#f0f4f8;border:2px solid #c5d2df;"
        "border-radius:10px;padding:12px 18px;margin-bottom:15px;'>",
        f"<h2 style=\"font-family:'Exo 2.0';color:#0077cc;margin:0;\">{name}</h2></div>",
        "<table style='width:100%;border-collapse:collapse;font-family:Arial;font-size:14px;color:#111;'>",
        "<tr style='background:#e8edf3;color:#000;'>"
        "<th style='width:90px;'>Icon</th><th>Item</th><th>Enchant</th>"
        "<th>Quality</th><th>Price</th><th>City</th></tr>"
    ]

    subtotal = 0
    for item in bundle.get("items", []):
        code = item.get("code") or item.get("item_id")
        if not code:
            continue

        priceinfo = price_lookup(df, code)
        if not priceinfo:
            continue

        price = priceinfo["price"]
        city = priceinfo["city"]
        quality = priceinfo["quality"]
        subtotal += price

        # точний enchant
        ench_match = "@" + code.split("@")[1] if "@" in code else "@0"

        # іконка
        icon_url = icon_path(code)
        if icon_url:
            img_tag = f"<img src='{icon_url}' style='width:100px;border:none;border-radius:8px;'>"
        else:
            img_tag = f"<!-- missing icon {code} -->"

        html.append(
            f"<tr style='background:#fff;border-bottom:1px solid #d9e2ec;'>"
            f"<td style='text-align:center;'>{img_tag}</td>"
            f"<td>{item.get('name', code)}</td>"
            f"<td style='text-align:center;'>{ench_match}</td>"
            f"<td style='text-align:center;'>{quality_text(quality)}</td>"
            f"<td style='text-align:center;'>{format_price(price)}</td>"
            f"<td style='text-align:center;'>{city}</td></tr>"
        )

    total = int(subtotal * (1 + MARKUP_PERCENT / 100))
    html.append(
        f"</table><div style='margin-top:10px;background:#f0f4f8;padding:8px;"
        f"border-radius:8px;'><b>Subtotal:</b> {format_price(subtotal)} | "
        f"<b>+{MARKUP_PERCENT}% →</b> "
        f"<b style='color:#004488'>Total: {format_price(total)}</b></div></body></html>"
    )

    filename = (
        name.lower().replace(" ", "_").replace("/", "_").replace("'", "") + ".html"
    )
    out_path = os.path.join(OUT_DIR, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

    print(f"[ok] saved {filename} | subtotal={subtotal:,} | total={total:,}")

print("[done] HTML generation complete. Borders removed, icons exact-match only.")
