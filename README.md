# 💄 Sephora Product Analytics

> **Retail analytics project** uncovering what actually drives product performance across 8,494 beauty products and 304 brands — beyond price alone. Built with Python and Tableau.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat&logo=python&logoColor=white)
![Tableau](https://img.shields.io/badge/Tableau-Dashboard-E97627?style=flat&logo=tableau&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Wrangling-150458?style=flat&logo=pandas&logoColor=white)
![Dataset](https://img.shields.io/badge/Dataset-8%2C494%20products-green?style=flat)
![Brands](https://img.shields.io/badge/Brands-304-blueviolet?style=flat)

---

## 📊 Live dashboard

**[→ View the interactive Tableau dashboard](https://public.tableau.com/views/SephoraProductPerformanceDashboard/Dashboard1)**

Explore price vs rating relationships, brand dominance, and customer engagement patterns — all filterable by category and brand.

---

## Business questions

This project was designed to answer questions that matter to retail buyers, category managers, and e-commerce strategists:

- Does a higher price actually correlate with better customer ratings?
- Which price range consistently delivers the best product performance?
- Which brands dominate customer engagement — and why?
- Are there underpriced products with outsized customer love?
- Which product categories show the biggest gap between price and satisfaction?

---

## The killer insight

> **Mid-range products ($20–$50) consistently outperform both budget and premium tiers on customer ratings.**
>
> Premium pricing does not guarantee customer satisfaction in beauty retail. The $20–$50 range delivers the highest average ratings across nearly every category — suggesting a "sweet spot" where quality perception meets accessibility. For retail buyers and category managers, this is a strong signal for assortment strategy and pricing decisions.

---

## Key findings

| Finding | Why it matters |
|---|---|
| **Higher price ≠ higher ratings** — the correlation is weak across all 9 categories | Challenges the assumption that premium products automatically earn customer trust — brand storytelling and formulation quality matter more |
| **Mid-range ($20–$50) products perform best** on average customer ratings | A clear signal for retail buyers: the best ROI on shelf space is not at the luxury end |
| **A small number of brands dominate "love counts"** (saves/wishlist adds) | Customer loyalty is highly concentrated — new brands face a structural disadvantage in organic discovery |
| **Rating distribution varies significantly by category** | Some categories (e.g. skincare) show more rating variance than others (e.g. fragrance) — different review behaviour requires different performance benchmarks |

---

## Data cleaning highlights

Raw data required significant preprocessing before analysis. Key steps in Python:

```python
import pandas as pd

df = pd.read_csv('product_info.csv')

# Standardise price: remove currency symbols, cast to float
df['price_usd'] = df['price_usd'].replace('[\$,]', '', regex=True).astype(float)

# Create price tier buckets for segmentation analysis
df['price_tier'] = pd.cut(
    df['price_usd'],
    bins=[0, 20, 50, 100, float('inf')],
    labels=['Budget (<$20)', 'Mid-range ($20–50)', 'Premium ($50–100)', 'Luxury ($100+)']
)

# Remove products with no ratings (insufficient data)
df = df[df['rating'].notna() & df['reviews'].notna()]

# Export cleaned dataset
df.to_csv('sephora_clean.csv', index=False)
```

---

## Project structure

```
Sephora-Product-Analytics/
├── data/
│   ├── product_info.csv          # Raw dataset
│   └── sephora_clean.csv         # Cleaned, analysis-ready dataset
├── src/
│   └── sephora_cleaning.py       # Full data cleaning pipeline
├── charts/
│   └── [dashboard screenshots]   # Static exports from Tableau
└── README.md
```

---

## How to run this project

```bash
# 1. Clone the repo
git clone https://github.com/Hazeezat-bit/Sephora-Product-Analytics.git
cd Sephora-Product-Analytics

# 2. Install dependencies
pip install pandas

# 3. Run the cleaning pipeline
python src/sephora_cleaning.py

# 4. Open the dashboard
# Visit: https://public.tableau.com/views/SephoraProductPerformanceDashboard/Dashboard1
```

**Raw CSV files** (large) are hosted externally:
📁 [Google Drive — raw data files](https://drive.google.com/drive/folders/1sIv0gYsbG-ihevMGO9hpaVUutPhAA__9)

---

## Tech stack

| Tool | Role |
|---|---|
| Python 3 | Data cleaning and preprocessing |
| pandas | Data manipulation, type casting, feature engineering |
| Tableau Public | Interactive dashboard and visualisation |

---

## Known limitations

| Issue | Note |
|---|---|
| Dataset is a static scrape — not live Sephora data | Findings reflect a point-in-time snapshot; prices and ratings shift seasonally |
| "Love count" metric is not standardised | Reflects saves/wishlist adds, which may be influenced by product listing age |
| No sales volume data available | High ratings ≠ high revenue — sales data would strengthen business conclusions |

---

## About the author

**Hazeezat Adebayo** — MSc Data Science (University of Padua) | Data Scientist & Analyst

[Portfolio](https://www.datascienceportfol.io/Hazeezatadebayo) · [LinkedIn](https://www.linkedin.com/in/hazeezat-adebayo-b460b922a/) · [GitHub](https://github.com/Hazeezat-bit)
