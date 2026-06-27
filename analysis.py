import pandas as pd
import numpy as np
import sys

sys.stdout.reconfigure(encoding="utf-8")

SEP  = "=" * 65
SEP2 = "-" * 65

df = pd.read_csv("vinted_summer_bestsellers.csv")

print(SEP)
print("  VINTED SUMMER CLOTHES -- BESTSELLER ANALYSIS")
print(SEP)

# ── 1. Overview ───────────────────────────────────────────────────────────────
print("\n[DATASET OVERVIEW]")
print(f"  Total listings  : {len(df)}")
print(f"  Sold listings   : {df['sold'].sum()}  ({df['sold'].mean()*100:.1f}% sell-through rate)")
print(f"  Avg price       : {df['price_eur'].mean():.2f} EUR")
print(f"  Avg discount    : {df['discount_pct'].mean():.1f}% off original price")
print(f"  Avg likes/item  : {df['likes'].mean():.1f}")
print()
print(df[["price_eur", "original_price_eur", "discount_pct",
          "likes", "views", "seller_rating"]].describe().round(2).to_string())

# ── 2. Missing values ─────────────────────────────────────────────────────────
print("\n[MISSING VALUES]")
missing = df.isnull().sum()
print(missing[missing > 0].to_string() if missing.any() else "  None")

# ── 3. Sell-through rate by category ─────────────────────────────────────────
print("\n[SELL-THROUGH RATE BY CATEGORY]")
cat = (
    df.groupby("category")
    .agg(
        listings=("listing_id", "count"),
        sold=("sold", "sum"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
        avg_views=("views", "mean"),
    )
    .sort_values("sell_through_pct", ascending=False)
    .round(2)
)
print(cat.to_string())

# ── 4. Most liked items (engagement = demand proxy) ───────────────────────────
print("\n[TOP 10 MOST LIKED LISTINGS]")
top_liked = (
    df[["title", "brand", "category", "size", "condition",
        "price_eur", "likes", "views", "sold"]]
    .sort_values("likes", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top_liked.index += 1
print(top_liked.to_string())

# ── 5. Most viewed items ──────────────────────────────────────────────────────
print("\n[TOP 10 MOST VIEWED LISTINGS]")
top_viewed = (
    df[["title", "brand", "category", "price_eur", "likes", "views", "sold"]]
    .sort_values("views", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top_viewed.index += 1
print(top_viewed.to_string())

# ── 6. Brand performance ──────────────────────────────────────────────────────
print("\n[BRAND PERFORMANCE]")
brand = (
    df.groupby("brand")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
        total_likes=("likes", "sum"),
    )
    .sort_values("total_likes", ascending=False)
    .round(2)
)
print(brand.to_string())

# ── 7. Condition analysis ─────────────────────────────────────────────────────
print("\n[CONDITION vs SELL-THROUGH & PRICE]")
cond_order = ["New with tags", "Like new", "Good", "Satisfactory"]
cond = (
    df.groupby("condition")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
    )
    .reindex(cond_order)
    .round(2)
)
print(cond.to_string())

# ── 8. Price segmentation ─────────────────────────────────────────────────────
print("\n[PRICE SEGMENT ANALYSIS]")
bins   = [0, 10, 20, 35, 100]
labels = ["Micro (<10 EUR)", "Low (10-20 EUR)", "Mid (20-35 EUR)", "High (35+ EUR)"]
df["price_segment"] = pd.cut(df["price_eur"], bins=bins, labels=labels)
seg = (
    df.groupby("price_segment", observed=True)
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
        avg_views=("views", "mean"),
    )
    .round(2)
)
print(seg.to_string())

# ── 9. Size demand ────────────────────────────────────────────────────────────
print("\n[SIZE DEMAND (sell-through & likes)]")
size_order = ["XS", "S", "M", "L", "XL"]
size = (
    df.groupby("size")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .reindex(size_order)
    .round(2)
)
print(size.to_string())

# ── 10. Color trends ──────────────────────────────────────────────────────────
print("\n[COLOR TRENDS (avg likes & sell-through)]")
color = (
    df.groupby("color")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .sort_values("avg_likes", ascending=False)
    .round(2)
)
print(color.to_string())

# ── 11. Discount vs sell-through ──────────────────────────────────────────────
print("\n[DISCOUNT LEVEL vs SELL-THROUGH]")
disc_bins   = [0, 20, 40, 60, 100]
disc_labels = ["Low (<20%)", "Mid (20-40%)", "High (40-60%)", "Deep (60%+)"]
df["discount_bucket"] = pd.cut(df["discount_pct"], bins=disc_bins, labels=disc_labels)
disc = (
    df.groupby("discount_bucket", observed=True)
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .round(2)
)
print(disc.to_string())

# ── 12. Days listed vs sold ───────────────────────────────────────────────────
print("\n[SPEED OF SALE: avg days listed]")
speed = (
    df.groupby("sold")["days_listed"]
    .agg(["mean", "median", "min", "max"])
    .round(1)
)
speed.index = speed.index.map({True: "Sold", False: "Unsold"})
print(speed.to_string())

# ── 13. Seller country ────────────────────────────────────────────────────────
print("\n[TOP SELLER COUNTRIES]")
country = (
    df.groupby("seller_country")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
    )
    .sort_values("listings", ascending=False)
    .round(2)
)
print(country.to_string())

# ── 14. Correlations ──────────────────────────────────────────────────────────
print("\n[CORRELATION WITH LIKES (demand proxy)]")
num = df[["price_eur", "discount_pct", "views", "seller_rating",
          "seller_sales", "days_listed", "favourited", "likes"]]
corr = num.corr()["likes"].drop("likes").sort_values(ascending=False).round(3)
print(corr.to_string())

# ── 15. Key insights ──────────────────────────────────────────────────────────
sold_df = df[df["sold"] == True]

best_cat      = cat["sell_through_pct"].idxmax()
best_brand    = brand["total_likes"].idxmax()
best_cond     = cond["sell_through_pct"].idxmax()
best_color    = color["avg_likes"].idxmax()
best_size     = size["sell_through_pct"].idxmax()
best_seg      = seg["sell_through_pct"].idxmax()
best_disc     = disc["sell_through_pct"].idxmax()
avg_sold_price = sold_df["price_eur"].mean()
overall_str   = df["sold"].mean() * 100

print("\n" + SEP)
print("  KEY INSIGHTS")
print(SEP)
print(f"  Overall sell-through rate  : {overall_str:.1f}%")
print(f"  Avg price of sold items    : {avg_sold_price:.2f} EUR")
print(f"  Best-selling category      : {best_cat}")
print(f"  Most engaged brand         : {best_brand}")
print(f"  Best condition to list     : {best_cond}")
print(f"  Trending color             : {best_color}")
print(f"  Most in-demand size        : {best_size}")
print(f"  Optimal price segment      : {best_seg}")
print(f"  Best discount bucket       : {best_disc}")
print(SEP)
