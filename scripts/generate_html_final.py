import os
import json
import pandas as pd

# === CONFIG ===
BUNDLES_FILE = r"C:\Albion_parser\bundles_full.json"
PRICES_FILE = r"C:\Albion_parser\items_prices_filtered.csv"
ICONS_DIR = r"C:\Albion_parser\icons"
OUT_DIR = r"C:\Albion_parser\out_html_europe"
MARKUP_PERCENT = 25
EXCEL_OUT = os.path.join(OUT_DIR, "bundle_prices.xlsx")


def find_best_icon(base_code):
    """Пошук іконки з fallback 8.3→8.2→8.1→без суфікса"""
    for ench in ("@3", "@2", "@1", ""):
        name = f"{base_code}{ench}.png"
        path = os.path.join(ICONS_DIR, name)
        if os.path.exists(path):
            abs_path = os.path.abspath(path).replace("\\", "/")
            return f"file:///{abs_path}", ench
    return None, ""


def price_lookup(df, base_code):
    """Пошук ціни з fallback 8.3→8.2→8.1→8.0"""
    for ench in ("@3", "@2", "@1", ""):
        code = f"{base_code}{ench}"
        row = df[df["item_id"] == code]
        if not row.empty:
            r = row.iloc[0]
            return {
                "code": code,
                "city": r.get("city", ""),
                "price": int(r.get("sell_price_min", 0)),
                "quality": int(r.get("quality", 0)),
                "found": ench,
            }
    return None


def quality_text(q):
    return {1: "Q1", 2: "Q2", 3: "Q3"}.get(q, "–")


def format_price(n):
    return f"{n:,.0f}".replace(",", " ")


print("[info] Loading data...")
bundles = json.load(open(BUNDLES_FILE, encoding="utf-8"))
df = pd.read_csv(PRICES_FILE)
os.makedirs(OUT_DIR, exist_ok=True)

excel_rows = []

for bundle in bundles:
    name = bundle.get("bundle_name", "Unnamed Bundle").strip()

    html = [
        "<!DOCTYPE html>",
        "<html lang='en'>",
        "<head><meta charset='UTF-8'>",
        f"<title>{name}</title>",
        "<style>",
        "body { background-color:#f8f9fb; color:#111; font-family:Arial, sans-serif; margin:20px; }",
        "table { width:100%; border-collapse:collapse; margin-top:15px; font-size:14px; }",
        "th { background:#e2e8f0; color:#111; text-align:left; padding:8px; border-bottom:2px solid #cbd5e1; }",
        "td { background:#fff; padding:10px; border-bottom:1px solid #e2e8f0; vertical-align:middle; }",
        "tr:nth-child(even) td { background:#f7fafc; }",
        "h2 { color:#0077cc; font-family:'Exo 2.0', sans-serif; margin-bottom:5px; }",
        "img { width:120px; height:auto; }",
        ".itemname { font-size:1.3em; font-weight:600; }",
        "</style></head><body>",
        f"<h2>{name}</h2>",
        "<table>",
        "<tr><th style='width:120px;'>Icon</th><th>Item</th><th>Enchant</th>"
        "<th>Quality</th><th>Price</th><th>City</th></tr>",
    ]

    subtotal = 0
    bundle_items = []

    for item in bundle.get("items", []):
        code_full = item.get("code") or item.get("item_id")
        if not code_full:
            continue

        base_code = code_full.split("@")[0]
        priceinfo = price_lookup(df, base_code)
        icon_url, icon_ench = find_best_icon(base_code)

        ench_display = priceinfo["found"] if priceinfo else icon_ench or "@?"
        tier = base_code.split("_")[0].replace("T", "T")

        display_name = item.get("name", base_code)
        display_name_full = f"{display_name} ({tier} {ench_display})"

        if not priceinfo:
            html.append(
                f"<tr><td style='text-align:center;'><img src='{icon_url or ''}'></td>"
                f"<td class='itemname'>{display_name_full}</td>"
                f"<td colspan='4' style='text-align:center;color:#888;'>no price</td></tr>"
            )
            continue

        price = priceinfo["price"]
        city = priceinfo["city"]
        quality = priceinfo["quality"]
        subtotal += price

        html.append(
            f"<tr>"
            f"<td style='text-align:center;'><img src='{icon_url or ''}'></td>"
            f"<td class='itemname'>{display_name_full}</td>"
            f"<td style='text-align:center;'>{ench_display}</td>"
            f"<td style='text-align:center;'>{quality_text(quality)}</td>"
            f"<td style='text-align:center;'>{format_price(price)}</td>"
            f"<td style='text-align:center;'>{city}</td>"
            f"</tr>"
        )

        bundle_items.append(
            {
                "Bundle": name,
                "Item": display_name_full,
                "Enchant": ench_display,
                "Quality": quality_text(quality),
                "City": city,
                "Price": price,
            }
        )

    total = int(subtotal * (1 + MARKUP_PERCENT / 100))
    html.append("</table>")
    html.append(
        f"<div style='margin-top:15px;padding:10px;background:#e2e8f0;border-radius:6px;font-size:15px;'>"
        f"<b>Subtotal:</b> {format_price(subtotal)} | "
        f"<b>+{MARKUP_PERCENT}% → Total:</b> "
        f"<span style='color:#0077cc;font-weight:bold;'>{format_price(total)}</span>"
        f"</div>"
    )
    html.append("</body></html>")

    safe_name = name.lower().replace(" ", "_").replace("/", "_").replace("'", "")
    out_path = os.path.join(OUT_DIR, f"{safe_name}.html")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

    for r in bundle_items:
        r["Subtotal"] = subtotal
        r["Total(+25%)"] = total
    excel_rows.extend(bundle_items)

    print(f"[ok] saved {safe_name}.html | subtotal={subtotal:,} | total={total:,}")

# === Excel Summary (aggregate per bundle, rounded to 0.1 million) ===
if excel_rows:
    df_excel = pd.DataFrame(excel_rows)
    summary = (
        df_excel.groupby("Bundle", as_index=False)
        .agg({"Total(+25%)": "max"})
        .rename(columns={"Total(+25%)": "Total"})
    )

    # Переводимо в мільйони з округленням до 0.1
    summary["Total (millions)"] = (summary["Total"] / 1_000_000).round(1)
    summary = summary[["Bundle", "Total (millions)"]]

    summary.to_excel(EXCEL_OUT, index=False)
    print(f"[done] Excel summary saved → {EXCEL_OUT} (rounded to 0.1 million per bundle)")

print("[done] HTML generation complete — white theme, 120px icons, full table layout, Excel summary aggregated.")
