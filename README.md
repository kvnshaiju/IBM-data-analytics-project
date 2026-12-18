# Video Game Sales Data Analysis

An end-to-end data analytics project exploring **16,323 video game titles (1980–2016)** sourced from VGChartz via Kaggle. The project covers data loading, profiling, cleaning, wide-to-long reshaping, distribution analysis, hypothesis testing, correlation analysis, EDA visualisations, key insights, and a fully interactive multi-section Streamlit dashboard.

**Student:** Kevin S · **Reg. No:** 26250149 · **Branch:** MCA · **Year:** 1st Year  
**College:** St. Aloysius (Deemed to be University), Mangaluru · **Date:** 18-12-2026

---

## Project Structure

```
ibm-data-analytics-project/
├── data/
│   ├── raw.csv               # Original VGChartz dataset (16,598 rows)
│   ├── clean.parquet         # Cleaned dataset (16,323 rows) — primary artifact
│   ├── clean_wide.csv        # Same as clean.parquet, CSV format
│   └── clean_long.csv        # Melted long format (65,292 rows — one row per game/region)
├── outputs/
│   ├── cleaning_log.csv              # Formal step-by-step cleaning record
│   ├── distribution_summary.csv      # Skew, kurtosis, IQR outliers, normality p-values
│   ├── 1_global_sales_by_platform.png
│   ├── 2_genre_by_region_heatmap.png
│   ├── 3_genre_trends_over_time.png
│   ├── 4_regional_correlation.png
│   └── 5_sales_distribution.png
├── src/
│   ├── stage1.py               # Load + basic profiling
│   ├── stage2_3_clean.py       # Profile + initial cleaning
│   ├── stage5_8_eda.py         # EDA charts (static matplotlib/seaborn)
│   └── rubric_stats_and_prep.py # Full cleaning log, distribution, stat tests
├── app.py                     # Streamlit interactive dashboard (9-section)
├── analysis.ipynb             # Reproducible Jupyter notebook (full pipeline)
├── requirements.txt           # Python dependencies
└── README.md
```

---

## Dataset

| Field | Detail |
|---|---|
| Source | [VGChartz](https://www.vgchartz.com/) via [Kaggle](https://www.kaggle.com/datasets/gregorut/videogamesales) |
| Raw rows | 16,598 |
| Cleaned rows | 16,323 (1980–2016) |
| Columns | Rank, Name, Platform, Year, Genre, Publisher, NA\_Sales, EU\_Sales, JP\_Sales, Other\_Sales, Global\_Sales |
| Sales unit | Millions of units sold |
| Platforms | 31 unique |
| Genres | 12 unique |
| Publishers | 578 unique |

**Post-2016 data is sparse (only 4 rows) and was excluded.** Mobile and digital sales are not represented.

---

## Pipeline Stages

### Stage 1 — Load & Profile (`src/stage1.py`)
- Reads `data/raw.csv` with pandas
- Prints shape, column names, head/tail/sample, uniqueness checks, year range, unique counts, missing values

### Stage 2–3 — Clean (`src/stage2_3_clean.py` / `src/rubric_stats_and_prep.py`)

| Step | Problem | Fix | Rows affected |
|---|---|---|---|
| 1 | Year is missing (NaN) | Drop rows | 271 |
| 2 | Year as float + 4 sparse post-2016 rows | Cast to int, filter ≤ 2016 | 4 |
| 3 | Publisher missing | Fill with `"Unknown"` | 36 |
| 4 | Exact duplicates | `drop_duplicates()` | 0 |

Outputs: `data/clean.parquet`, `data/clean_wide.csv`, `data/clean_long.csv`, `outputs/cleaning_log.csv`

### Stage 4 — Manipulation (wide → long reshape)
- Original wide format: **16,323 × 11** (one row per game)
- Used `pd.melt()` to unpivot the four region sales columns into a `Region` + `Sales` pair
- Long format: **65,292 × 9** (one row per game per region)
- Saved to `data/clean_long.csv` — used for all regional group-by analyses

### Stage 5 — Distributions (`src/rubric_stats_and_prep.py`)
Computed for all five sales columns: mean, median, std, IQR, skewness, kurtosis, IQR outlier count, D'Agostino normality test p-value.

**All columns are extremely right-skewed and non-normal** (skewness 11–24, kurtosis 191–1,013, all normality p ≈ 0).

Output: `outputs/distribution_summary.csv`

### Stage 6 — Statistical Tests (`src/rubric_stats_and_prep.py`)

| Test | Result |
|---|---|
| **Chi-square** (Genre × Region, JP vs NA) | χ² = 1,156.8, p = 3.3×10⁻²⁴¹, Cramér's V = 0.254 — significant moderate effect |
| **Kruskal-Wallis** (Global Sales, Top 5 platforms) | H = 465.8, p = 1.6×10⁻⁹⁹ — significant differences across platforms |
| **Linear Regression** (Global ~ NA + EU) | R² = 0.965, NA coeff = 1.150, EU coeff = 1.351 |
| **Bootstrap CI** (median Global Sales, 1,000 resamples) | Observed: 0.17M, 95% CI: [0.17M, 0.18M] |

### Stage 7 — Correlation
- Pearson and Spearman correlation matrices for all five sales columns
- Key finding: Pearson JP↔NA = +0.451 (inflated by shared mega-hits), Spearman JP↔NA = −0.226 (true rank divergence)

### Stage 8 — Visualisation / EDA Charts (`src/stage5_8_eda.py`)
Generates 5 static high-DPI charts saved to `outputs/`.

---

## Key Findings

1. **PS2 is the undisputed leader** — 1,233M global sales, nearly 300M ahead of second-place Xbox 360 (970M).
2. **Action + Sports = 30%+ of global revenue** — Action (1,723M) and Sports (1,309M) dominate every region except Japan.
3. **Japan is a structurally different market** — Role-Playing outranks Action in Japan (the only region). Spearman JP↔NA = −0.226 (rank-order inverse). JP↔Global = 0.613 vs NA↔Global = 0.941.
4. **NA + EU predict global outcomes with 96.5% accuracy** — R² = 0.965 with just two predictors.
5. **Industry peaked 2008–2009** — Total annual sales peaked in the Wii/DS era and contracted through 2016.

---

## Correlations

| Pair | Pearson | Spearman |
|---|---|---|
| NA ↔ Global | **0.941** | 0.795 |
| EU ↔ Global | **0.903** | 0.697 |
| JP ↔ Global | 0.613 | 0.155 |
| JP ↔ NA | 0.451 | **−0.226** |
| Other ↔ EU | 0.726 | 0.767 |

---

## Streamlit Dashboard (`app.py`)

A fully interactive 9-section single-page dashboard with:

- **Dark glassmorphic Bento-grid theme** — `rgba(13,19,34,0.78)` background, `backdrop-filter: blur`, electric cyan `#00F0FF` accents
- **Fixed left sidebar** — live scroll-spy navigation with emoji icons, auto-highlights the active section as you scroll
- **Fixed right panel** (260 px) — student profile card, project details card with Kaggle link, and **AI Assistant chatbot** (Groq-powered)
- **Global Filters popover** — Year range, Region, Genre, Platform — all sections update on apply
- **Project intro block** — title, problem statement, about-the-data, and objectives cards at the top

### 9 Sections

| # | Section | Contents |
|---|---|---|
| 📊 01 | **Data Table** | 4 dynamic KPI Bento cards, searchable/sortable game table, granularity note |
| 🔍 02 | **Profile** | Column profile (dtype, null, unique, example), `describe()`, categorical summary |
| ✨ 03 | **Cleaning** | KPI cards (16,598→16,323), cleaning log table, Year distribution bar chart |
| 🔁 04 | **Manipulation** | Wide→long reshape explanation, long-format preview, Region×Genre share pivot |
| 📈 05 | **Distribution** | Interactive column selector, histogram (log y) + box plot, skewness/kurtosis/IQR/normality metrics, distribution summary CSV |
| 🧰 06 | **Statistics** | 2×2 Bento grid: Chi-square (JP vs NA), Kruskal-Wallis (Top 5 platforms), Linear Regression (NA+EU→Global), Bootstrap 95% CI — with plain-English takeaways |
| 🗺 07 | **Correlation** | Pearson/Spearman toggle heatmap, JP↔NA flip explanation card, correlation ≠ causation note |
| 🌟 08 | **Visualisation** | Top 10 Platforms bar (PS2 coral), stacked Genre % share by Region, Genre trends 1980–2016, Top 15 Publishers bar + genre breakdown + detail table |
| 💡 09 | **Insights** | 5 ranked insights with chart references, limitations, 2 recommendations, CSV download button |

### AI Assistant (Groq)

An in-panel AI chatbot powered by **Groq's `llama-3.3-70b-versatile`** model, embedded directly in the right panel.

- Users supply their own **Groq API key** (free at [console.groq.com](https://console.groq.com)) — it is used directly in the browser via `fetch()` and never stored server-side
- Pre-loaded with the full dataset context, all statistical results, and key findings
- Supports multi-turn conversation (keeps last 10 turns as context)
- Status dot: grey (offline) → green (ready) → amber (generating)

---

## Notebook (`analysis.ipynb`)

A fully reproducible Jupyter notebook that mirrors the entire pipeline — from raw load through cleaning, wide→long reshape, distribution analysis, all 4 statistical tests, correlation matrices, and all 5 EDA charts. Cells can be run top-to-bottom to regenerate every output file.

---

## Setup & Usage

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run individual pipeline scripts
```bash
python src/stage1.py                 # Load + profile
python src/rubric_stats_and_prep.py  # Clean + stat tests (regenerates all data files)
python src/stage5_8_eda.py           # Static EDA charts
```

### Launch the dashboard
```bash
python -m streamlit run app.py
```
Opens at **http://localhost:8501**

### Open the notebook
```bash
jupyter notebook analysis.ipynb
```

---

## Requirements

```
streamlit
pandas
numpy
plotly
scipy
pyarrow
statsmodels
matplotlib
seaborn
scikit-learn
groq
```

---

## Limitations

- Data ends at 2016; mobile, digital, and subscription revenue are excluded
- VGChartz figures are crowd-sourced estimates, not publisher-audited actuals
- Correlation ≠ causation (NA/EU dominance reflects market size, not cause)
- Publisher consolidation is untracked across years
- AI Assistant requires an active internet connection and a valid Groq API key
