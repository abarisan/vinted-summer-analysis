import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

categories   = ["Dresses", "T-Shirts", "Shorts", "Swimwear", "Sandals",
                "Sunglasses", "Hats", "Linen Tops", "Skirts", "Jumpsuits"]
brands       = ["Zara", "H&M", "Mango", "Shein", "Pull&Bear", "Bershka",
                "Stradivarius", "Nike", "Adidas", "Primark", "Uniqlo", "ASOS"]
colors       = ["White", "Beige", "Blue", "Yellow", "Pink", "Green", "Coral", "Navy", "Black"]
sizes        = ["XS", "S", "M", "L", "XL"]
conditions   = ["New with tags", "Like new", "Good", "Satisfactory"]
cond_weights = [0.15, 0.35, 0.35, 0.15]
countries    = ["France", "Germany", "Belgium", "Spain", "Italy", "Netherlands"]

n = 300

data = {
    "listing_id"       : [f"VTD{str(i).zfill(7)}" for i in range(1, n + 1)],
    "title"            : [
        f"{random.choice(colors)} {random.choice(categories)} {random.choice(brands)}"
        for _ in range(n)
    ],
    "category"         : [random.choice(categories) for _ in range(n)],
    "brand"            : [random.choice(brands) for _ in range(n)],
    "size"             : [random.choice(sizes) for _ in range(n)],
    "condition"        : np.random.choice(conditions, n, p=cond_weights),
    "color"            : [random.choice(colors) for _ in range(n)],
    "price_eur"        : np.round(np.random.uniform(3.0, 60.0, n), 2),
    "original_price_eur": np.round(np.random.uniform(15.0, 120.0, n), 2),
    "likes"            : np.random.randint(0, 800, n),
    "views"            : np.random.randint(10, 5000, n),
    "seller_rating"    : np.round(np.random.uniform(3.5, 5.0, n), 1),
    "seller_sales"     : np.random.randint(1, 500, n),
    "days_listed"      : np.random.randint(1, 90, n),
    "sold"             : np.random.choice([True, False], n, p=[0.55, 0.45]),
    "seller_country"   : [random.choice(countries) for _ in range(n)],
    "favourited"       : np.random.randint(0, 200, n),
}

df = pd.DataFrame(data)

# Discount % off original price
df["discount_pct"] = np.round(
    (1 - df["price_eur"] / df["original_price_eur"]) * 100, 1
).clip(0, 90)

# Conversion rate proxy: sold / views
df["conversion_rate"] = np.where(
    df["sold"],
    np.round(np.random.uniform(0.01, 0.15, n), 3),
    0.0
)

df.to_csv("vinted_summer_bestsellers.csv", index=False)
print(f"Dataset generated: {n} listings saved to vinted_summer_bestsellers.csv")
