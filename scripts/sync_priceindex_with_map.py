import pandas as pd
from datetime import datetime, timedelta, timezone

print("[info] Loading files...")

# === Load map and priceindex ===
map_df = pd.read_csv("items_bundles_full.csv", encoding="utf-8")
prices = pd.read_csv("priceindex.csv", encoding="utf-8")

print(f"[ok] Map rows: {len(map_df)}")
print(f"[ok] Price rows: {len(prices)}")

# === Normalize datetime columns ===
for col in ["sell_price_min_date", "sell_price_max_date"]:
    prices[col] = pd.to_datetime(prices[col], errors="coerce", utc=True)

# === Time filters ===
cutoff_primary = datetime.now(timezone.utc) - timedelta(hours=12)
cutoff_fallback = datetime.now(timezone.utc) - timedelta(hours=48)

# === Build enchanted variant list ===
codes_with_enchants = []
for c in map_df["code"].unique():
    codes_with_enchants += [f"{c}", f"{c}@1", f"{c}@2", f"{c}@3"]

prices = prices[prices["item_id"].isin(codes_with_enchants)]
print(f"[info] Enchanted variants kept: {len(prices)} rows")

# === Filter by freshness ===
recent = prices[prices["sell_price_min_date"] > cutoff_primary]
fallback = prices[
    (prices["sell_price_min_date"] > cutoff_fallback)
    | (prices["sell_price_min"] > 0)
]
fresh = recent if len(recent) > len(fallback) * 0.3 else fallback
if len(fresh) < 1000:
    print(f"[warn] only {len(fresh)} rows newer than 12h — using fallback ({len(fallback)})")

fresh = fresh.copy()
fresh["item_id"] = fresh["item_id"].astype(str).str.strip()

# === Expand map for all enchant levels ===
expanded_rows = []
for _, row in map_df.iterrows():
    for suffix in ["", "@1", "@2", "@3"]:
        new_row = row.copy()
        new_row["code"] = f"{row['code']}{suffix}"
        expanded_rows.append(new_row)
map_expanded = pd.DataFrame(expanded_rows)

# === Merge expanded map with filtered prices ===
merged = pd.merge(map_expanded, fresh, left_on="code", right_on="item_id", how="left")

# === Stats ===
stats = {f"@{i}": merged["item_id"].astype(str).str.contains(f"@{i}", regex=False).sum() for i in range(4)}
print(f"[info] Всього товарів у мапі (включно з енчантами): {len(map_expanded)}")
print(f"[ok] Знайдено у priceindex: {merged['item_id'].notna().sum()}")
missing = merged["item_id"].isna().sum()
print(f"[warn] Відсутні ціни у: {missing} позиціях")

for k, v in stats.items():
    print(f"[stats] {k:>3}: {v:>6}")

# === Save results ===
merged.to_csv("items_prices_filtered.csv", index=False, encoding="utf-8-sig")
missing_df = merged[merged["item_id"].isna()]
missing_df.to_csv("missing_prices.csv", index=False, encoding="utf-8-sig")

print("[ok] Saved filtered: items_prices_filtered.csv")
print("[ok] Saved missing:  missing_prices.csv")
print("[done] Синхронізація завершена ✅")
