import os
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression

os.makedirs("outputs", exist_ok=True)

# =============================================================================
# STAGE 2-3  Formal cleaning pipeline with log
# =============================================================================

raw = pd.read_csv("data/raw.csv")
cleaning_log = []

# --- Step 1: Drop rows where Year is missing ---------------------------------
rows_before = len(raw)
df = raw.dropna(subset=["Year"]).copy()
rows_after = len(df)
cleaning_log.append({
    "step": 1,
    "problem": "Year is missing (NaN)",
    "fix": "Drop rows with null Year",
    "rows_before": rows_before,
    "rows_after": rows_after,
    "rows_affected": rows_before - rows_after,
})

# --- Step 2: Convert Year to int, cut at 2016 --------------------------------
rows_before = len(df)
df["Year"] = df["Year"].astype(int)
df = df[df["Year"] <= 2016].copy()
rows_after = len(df)
cleaning_log.append({
    "step": 2,
    "problem": "Year stored as float; 4 sparse post-2016 rows (2017, 2020)",
    "fix": "Cast Year to int and filter Year <= 2016",
    "rows_before": rows_before,
    "rows_after": rows_after,
    "rows_affected": rows_before - rows_after,
})

# --- Step 3: Fill missing Publisher ------------------------------------------
rows_before = len(df)
missing_pub = df["Publisher"].isnull().sum()
df["Publisher"] = df["Publisher"].fillna("Unknown")
rows_after = len(df)
cleaning_log.append({
    "step": 3,
    "problem": f"Publisher missing in {missing_pub} rows",
    "fix": "Fill missing Publisher with 'Unknown'",
    "rows_before": rows_before,
    "rows_after": rows_after,
    "rows_affected": missing_pub,
})

# --- Step 4: Remove exact duplicates -----------------------------------------
rows_before = len(df)
df = df.drop_duplicates()
rows_after = len(df)
cleaning_log.append({
    "step": 4,
    "problem": "Exact duplicate rows",
    "fix": "Drop duplicates via drop_duplicates()",
    "rows_before": rows_before,
    "rows_after": rows_after,
    "rows_affected": rows_before - rows_after,
})

# Print and save cleaning log
log_df = pd.DataFrame(cleaning_log)
print("=== Cleaning Log ===")
print(log_df.to_string(index=False))
log_df.to_csv("outputs/cleaning_log.csv", index=False)
print("Saved: outputs/cleaning_log.csv")

# =============================================================================
# Save cleaned datasets
# =============================================================================

# Parquet
df.to_parquet("data/clean.parquet", index=False)
print(f"\nSaved: data/clean.parquet  shape={df.shape}")

# Wide CSV (replaces the previous clean_wide.csv, now cut at 2016)
df.to_csv("data/clean_wide.csv", index=False)
print(f"Saved: data/clean_wide.csv  shape={df.shape}")

# Long CSV
id_cols   = ["Rank", "Name", "Platform", "Year", "Genre", "Publisher", "Global_Sales"]
sales_cols = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
df_long = pd.melt(df, id_vars=id_cols, value_vars=sales_cols,
                  var_name="Region", value_name="Sales")
df_long["Region"] = df_long["Region"].str.replace("_Sales", "", regex=False)
df_long.to_csv("data/clean_long.csv", index=False)
print(f"Saved: data/clean_long.csv  shape={df_long.shape}")

print(f"\nFinal clean dataset: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"Missing values after cleaning:\n{df.isnull().sum().to_string()}")

# =============================================================================
# STAGE 5  Distribution metrics
# =============================================================================

sales_cols_all = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]

dist_records = []
for col in sales_cols_all:
    s = df[col].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    outlier_count = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
    _, p_norm = stats.normaltest(s)
    dist_records.append({
        "column":        col,
        "mean":          round(s.mean(), 4),
        "median":        round(s.median(), 4),
        "std":           round(s.std(), 4),
        "IQR":           round(iqr, 4),
        "skewness":      round(s.skew(), 4),
        "kurtosis":      round(s.kurtosis(), 4),
        "IQR_outliers":  outlier_count,
        "normaltest_p":  round(p_norm, 6),
    })

dist_df = pd.DataFrame(dist_records)
print("\n=== Stage 5: Distribution Summary ===")
print(dist_df.to_string(index=False))
dist_df.to_csv("outputs/distribution_summary.csv", index=False)
print("Saved: outputs/distribution_summary.csv")

# =============================================================================
# STAGE 6  Statistical Tests (P27)
# =============================================================================

print("\n=== Stage 6: Statistical Tests ===")

# --- 6a: Chi-square: Genre vs Region (JP vs NA) ------------------------------
print("\n-- 6a: Chi-square: Genre x Region (JP vs NA) --")
# Count titles with non-zero sales per genre per region (JP vs NA only)
jp_na = df_long[df_long["Region"].isin(["JP", "NA"]) & (df_long["Sales"] > 0)].copy()
contingency = pd.crosstab(jp_na["Genre"], jp_na["Region"])
chi2, p_chi2, dof, expected = stats.chi2_contingency(contingency)
n = contingency.values.sum()
cramers_v = np.sqrt(chi2 / (n * (min(contingency.shape) - 1)))
print(f"  Chi2 statistic : {chi2:.4f}")
print(f"  Degrees of freedom: {dof}")
print(f"  p-value        : {p_chi2:.6e}")
print(f"  Cramer's V     : {cramers_v:.4f}")
if p_chi2 < 0.05:
    print("  Result: Significant association between Genre and Region (JP vs NA)")
else:
    print("  Result: No significant association detected")

# --- 6b: Kruskal-Wallis: Global_Sales across Top 5 platforms -----------------
print("\n-- 6b: Kruskal-Wallis: Global_Sales across Top 5 Platforms --")
top5_plat = ["PS2", "X360", "PS3", "Wii", "DS"]
groups = [df[df["Platform"] == p]["Global_Sales"].values for p in top5_plat]
h_stat, p_kw = stats.kruskal(*groups)
print(f"  Platforms tested: {top5_plat}")
for plat, grp in zip(top5_plat, groups):
    print(f"    {plat:5s}: n={len(grp):4d}  median={np.median(grp):.3f}M")
print(f"  H statistic : {h_stat:.4f}")
print(f"  p-value     : {p_kw:.6e}")
if p_kw < 0.05:
    print("  Result: Significant difference in Global_Sales across platforms")
else:
    print("  Result: No significant difference detected")

# --- 6c: Linear Regression: Global_Sales ~ NA_Sales + EU_Sales ---------------
print("\n-- 6c: Linear Regression: Global_Sales ~ NA_Sales + EU_Sales --")
X = df[["NA_Sales", "EU_Sales"]].values
y = df["Global_Sales"].values
model = LinearRegression()
model.fit(X, y)
r_sq = model.score(X, y)
print(f"  Intercept        : {model.intercept_:.6f}")
print(f"  Coeff NA_Sales   : {model.coef_[0]:.6f}")
print(f"  Coeff EU_Sales   : {model.coef_[1]:.6f}")
print(f"  R-squared        : {r_sq:.6f}")

# --- 6d: 95% Bootstrap CI for median Global_Sales ----------------------------
print("\n-- 6d: Bootstrap 95% CI for Median Global_Sales (1000 resamples) --")
rng = np.random.default_rng(42)
boot_medians = [
    np.median(rng.choice(df["Global_Sales"].values, size=len(df), replace=True))
    for _ in range(1000)
]
ci_lo, ci_hi = np.percentile(boot_medians, [2.5, 97.5])
observed_median = df["Global_Sales"].median()
print(f"  Observed median  : {observed_median:.4f}M")
print(f"  95% Bootstrap CI : [{ci_lo:.4f}M, {ci_hi:.4f}M]")

# --- Correlation matrices ----------------------------------------------------
print("\n=== Pearson Correlation Matrix ===")
pearson = df[sales_cols_all].corr(method="pearson")
print(pearson.round(3).to_string())

print("\n=== Spearman Correlation Matrix ===")
spearman = df[sales_cols_all].corr(method="spearman")
print(spearman.round(3).to_string())

print("\n=== Done ===")
