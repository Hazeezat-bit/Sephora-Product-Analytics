"""
sephora_cleaning.py
────────────────────────────────────────────────────────────────────────────
Cleans and merges Sephora product and review data for Tableau analysis.

Inputs  (place in data/raw/):
    product_info.csv
    reviews_0-250.csv
    reviews_250-500.csv
    reviews_500-750.csv
    reviews_750-1250.csv
    reviews_1250-end.csv

Output:
    data/sephora_clean.csv   ← ready for Tableau

Usage:
    python src/sephora_cleaning.py
────────────────────────────────────────────────────────────────────────────
"""

import os
import pandas as pd
import numpy as np

# ── CONFIG ────────────────────────────────────────────────────────────────────

RAW_DIR    = os.path.join("data", "raw")
OUTPUT_DIR = "data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "sephora_clean.csv")

REVIEW_FILES = [
    "reviews_0-250.csv",
    "reviews_250-500.csv",
    "reviews_500-750.csv",
    "reviews_750-1250.csv",
    "reviews_1250-end.csv",
]

KEEP_COLS = [
    "product_id",
    "product_name",
    "brand_name",
    "loves_count",
    "rating",
    "reviews",
    "price_usd",
    "value_price_usd",
    "sale_price_usd",
    "limited_edition",
    "new",
    "online_only",
    "out_of_stock",
    "sephora_exclusive",
    "highlights",
    "primary_category",
    "secondary_category",
    "tertiary_category",
]


# ── HELPERS ───────────────────────────────────────────────────────────────────

def price_tier(price: float) -> str:
    """Assign a human-readable price tier label."""
    if price < 20:
        return "Budget (< $20)"
    elif price < 50:
        return "Mid-range ($20–$50)"
    elif price < 100:
        return "Premium ($50–$100)"
    else:
        return "Luxury ($100+)"


def bool_to_label(series: pd.Series) -> pd.Series:
    """Convert 0/1 integer flags to readable Yes/No labels."""
    return series.map({1: "Yes", 0: "No"}).fillna("No")


# ── STEP 1: LOAD PRODUCTS ─────────────────────────────────────────────────────

def load_products(raw_dir: str) -> pd.DataFrame:
    """Load product_info.csv and select relevant columns."""
    path = os.path.join(raw_dir, "product_info.csv")
    products = pd.read_csv(path)

    print(f"[1/5] Products loaded — {len(products):,} rows, {len(products.columns)} columns")

    # Keep only analysis-relevant columns
    products = products[KEEP_COLS]

    return products


# ── STEP 2: CLEAN PRODUCTS ────────────────────────────────────────────────────

def clean_products(products: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and enrich the products dataframe:
      - Drop rows missing price or category (unusable for analysis)
      - Fill missing numeric fields with sensible defaults
      - Convert binary flags to Yes/No labels
      - Engineer new features: on_sale, price_tier
    """
    before = len(products)
    products = products.dropna(subset=["price_usd", "primary_category"])
    dropped = before - len(products)
    print(f"[2/5] Dropped {dropped} rows with missing price or category — {len(products):,} remaining")

    # Fill missing engagement metrics
    products["rating"]      = products["rating"].fillna(0).round(2)
    products["reviews"]     = products["reviews"].fillna(0).astype(int)
    products["loves_count"] = products["loves_count"].fillna(0).astype(int)

    # Fill missing price variants with the base price
    products["sale_price_usd"]  = products["sale_price_usd"].fillna(products["price_usd"])
    products["value_price_usd"] = products["value_price_usd"].fillna(products["price_usd"])

    # Convert boolean flags to readable labels
    flag_cols = ["limited_edition", "new", "online_only", "out_of_stock", "sephora_exclusive"]
    for col in flag_cols:
        products[col] = bool_to_label(products[col])

    # Engineered features
    products["on_sale"]    = (products["sale_price_usd"] < products["price_usd"]).map({True: "Yes", False: "No"})
    products["price_tier"] = products["price_usd"].apply(price_tier)

    return products


# ── STEP 3: LOAD & AGGREGATE REVIEWS ─────────────────────────────────────────

def load_review_summary(raw_dir: str) -> pd.DataFrame:
    """
    Load all review CSV files, concatenate them, and aggregate
    per product_id: review count + average rating.
    """
    frames = []
    for filename in REVIEW_FILES:
        path = os.path.join(raw_dir, filename)
        if not os.path.exists(path):
            print(f"  ⚠️  {filename} not found — skipping")
            continue
        df = pd.read_csv(path, low_memory=False)
        frames.append(df)
        print(f"  ✓  {filename} — {len(df):,} rows")

    if not frames:
        raise FileNotFoundError("No review files found. Check your data/raw/ directory.")

    reviews = pd.concat(frames, ignore_index=True)
    print(f"[3/5] Reviews loaded — {len(reviews):,} total rows")

    review_summary = (
        reviews.groupby("product_id")
        .agg(review_count=("rating", "count"), avg_rating=("rating", "mean"))
        .reset_index()
    )
    review_summary["avg_rating"] = review_summary["avg_rating"].round(2)

    print(f"      Review summary built — {len(review_summary):,} unique products")
    return review_summary


# ── STEP 4: MERGE PRODUCTS + REVIEWS ─────────────────────────────────────────

def merge_products_reviews(products: pd.DataFrame, review_summary: pd.DataFrame) -> pd.DataFrame:
    """
    Left-join review summary onto products.
    Prefer review-file stats where available; fall back to product_info stats.
    """
    df = products.merge(review_summary, on="product_id", how="left")

    df["rating"]  = df["avg_rating"].fillna(df["rating"])
    df["reviews"] = df["review_count"].fillna(df["reviews"]).astype(int)

    df = df.drop(columns=["avg_rating", "review_count"])

    print(f"[4/5] Products and reviews merged — {len(df):,} rows, {len(df.columns)} columns")
    return df


# ── STEP 5: VALIDATE & SAVE ───────────────────────────────────────────────────

def validate_and_save(df: pd.DataFrame, output_path: str) -> None:
    """Print a summary report and save the cleaned CSV."""
    print("\n[5/5] Final validation:")
    print(f"      Rows            : {len(df):,}")
    print(f"      Columns         : {len(df.columns)}")
    print(f"      Brands          : {df['brand_name'].nunique():,}")
    print(f"      Price range     : ${df['price_usd'].min():.2f} — ${df['price_usd'].max():.2f}")
    print(f"      Rating range    : {df['rating'].min()} — {df['rating'].max()}")
    print(f"      Missing values  :\n{df.isnull().sum()[df.isnull().sum() > 0]}")

    print(f"\n      Price tier distribution:")
    tier_order = ["Budget (< $20)", "Mid-range ($20–$50)", "Premium ($50–$100)", "Luxury ($100+)"]
    for tier in tier_order:
        count = (df["price_tier"] == tier).sum()
        pct   = count / len(df) * 100
        print(f"        {tier:<25} {count:>5,}  ({pct:.1f}%)")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\n✅ Saved → {output_path}")
    print(f"   Columns: {list(df.columns)}")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Sephora Product Analytics — Data Cleaning Pipeline")
    print("=" * 60 + "\n")

    products       = load_products(RAW_DIR)
    products       = clean_products(products)
    review_summary = load_review_summary(RAW_DIR)
    df             = merge_products_reviews(products, review_summary)

    validate_and_save(df, OUTPUT_FILE)

    print("\nDone. Open data/sephora_clean.csv in Tableau to begin analysis.")


if __name__ == "__main__":
    main()
