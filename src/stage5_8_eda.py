import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# ── Setup ─────────────────────────────────────────────────────────────────────
os.makedirs("outputs", exist_ok=True)

wide = pd.read_csv("data/clean_wide.csv")
long = pd.read_csv("data/clean_long.csv", keep_default_na=False, na_values=[""])

sns.set_theme(style="whitegrid", palette="muted")
DPI = 150

# ── 1. Summary statistics ─────────────────────────────────────────────────────

print("=== Top 5 Platforms by Total Global_Sales (millions) ===")
top_platforms = (
    wide.groupby("Platform")["Global_Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)
print(top_platforms.to_string())

print("\n=== Top 5 Genres by Total Global_Sales (millions) ===")
top_genres = (
    wide.groupby("Genre")["Global_Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)
print(top_genres.to_string())

print("\n=== Top Genre per Region ===")
for region in ["NA", "EU", "JP", "Other"]:
    subset = long[long["Region"] == region]
    top = subset.groupby("Genre")["Sales"].sum().idxmax()
    total = subset.groupby("Genre")["Sales"].sum().max()
    print(f"  {region:6s}: {top} ({total:.1f}M)")

print("\n=== Pearson Correlation Matrix ===")
corr_cols = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]
corr = wide[corr_cols].corr()
print(corr.round(3).to_string())

# ── Chart 1: Top 10 platforms by Global Sales ─────────────────────────────────
print("\n--- Saving chart 1 ---")
top10_plat = (
    wide.groupby("Platform")["Global_Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values()          # ascending for horizontal bar readability
)

fig, ax = plt.subplots(figsize=(9, 6))
bars = ax.barh(top10_plat.index, top10_plat.values, color=sns.color_palette("muted", 10))
ax.set_xlabel("Total Global Sales (millions)", fontsize=11)
ax.set_title("Top 10 Platforms by Total Global Sales", fontsize=13, fontweight="bold")
for bar, val in zip(bars, top10_plat.values):
    ax.text(val + 10, bar.get_y() + bar.get_height() / 2,
            f"{val:.0f}M", va="center", fontsize=9)
ax.set_xlim(0, top10_plat.max() * 1.15)
plt.tight_layout()
fig.savefig("outputs/1_global_sales_by_platform.png", dpi=DPI)
plt.close(fig)
print("    Saved: outputs/1_global_sales_by_platform.png")

# ── Chart 2: Heatmap — Genre x Region ────────────────────────────────────────
print("--- Saving chart 2 ---")
pivot = (
    long.groupby(["Genre", "Region"])["Sales"]
    .sum()
    .unstack("Region")
    [["NA", "EU", "JP", "Other"]]   # consistent column order
)

fig, ax = plt.subplots(figsize=(8, 7))
sns.heatmap(
    pivot,
    annot=True,
    fmt=".0f",
    cmap="YlOrRd",
    linewidths=0.4,
    ax=ax,
    cbar_kws={"label": "Total Sales (millions)"},
)
ax.set_title("Total Sales by Genre and Region", fontsize=13, fontweight="bold")
ax.set_xlabel("Region", fontsize=11)
ax.set_ylabel("Genre", fontsize=11)
plt.tight_layout()
fig.savefig("outputs/2_genre_by_region_heatmap.png", dpi=DPI)
plt.close(fig)
print("    Saved: outputs/2_genre_by_region_heatmap.png")

# ── Chart 3: Genre trends over time (1995-2016, Top 5 genres) ─────────────────
print("--- Saving chart 3 ---")
top5_genres = top_genres.index.tolist()

trend_df = (
    wide[wide["Year"].between(1995, 2016) & wide["Genre"].isin(top5_genres)]
    .groupby(["Year", "Genre"])["Global_Sales"]
    .sum()
    .reset_index()
)

fig, ax = plt.subplots(figsize=(11, 6))
palette = sns.color_palette("tab10", len(top5_genres))
for color, genre in zip(palette, top5_genres):
    subset = trend_df[trend_df["Genre"] == genre]
    ax.plot(subset["Year"], subset["Global_Sales"], marker="o", markersize=4,
            linewidth=2, label=genre, color=color)

ax.set_xlabel("Year", fontsize=11)
ax.set_ylabel("Total Global Sales (millions)", fontsize=11)
ax.set_title("Top 5 Genre Sales Over Time (1995-2016)", fontsize=13, fontweight="bold")
ax.legend(title="Genre", fontsize=9)
ax.set_xticks(range(1995, 2017, 2))
plt.tight_layout()
fig.savefig("outputs/3_genre_trends_over_time.png", dpi=DPI)
plt.close(fig)
print("    Saved: outputs/3_genre_trends_over_time.png")

# ── Chart 4: Correlation heatmap ──────────────────────────────────────────────
print("--- Saving chart 4 ---")
fig, ax = plt.subplots(figsize=(7, 6))
mask = pd.DataFrame(False, index=corr.index, columns=corr.columns)
# mask upper triangle for cleaner look
import numpy as np
mask_upper = np.triu(np.ones_like(corr, dtype=bool), k=1)

sns.heatmap(
    corr,
    mask=mask_upper,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    square=True,
    linewidths=0.5,
    ax=ax,
    cbar_kws={"shrink": 0.8},
)
ax.set_title("Pearson Correlation: Regional & Global Sales", fontsize=13, fontweight="bold")
plt.tight_layout()
fig.savefig("outputs/4_regional_correlation.png", dpi=DPI)
plt.close(fig)
print("    Saved: outputs/4_regional_correlation.png")

# ── Chart 5: Sales distribution (log-scaled histogram) ───────────────────────
print("--- Saving chart 5 ---")
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(wide["Global_Sales"], bins=80, color=sns.color_palette("muted")[0],
        edgecolor="white", linewidth=0.3)
ax.set_yscale("log")
ax.set_xlabel("Global Sales (millions)", fontsize=11)
ax.set_ylabel("Number of Games (log scale)", fontsize=11)
ax.set_title("Distribution of Global Sales (log-scaled y-axis)", fontsize=13, fontweight="bold")

# Annotate median and 99th percentile
median_val = wide["Global_Sales"].median()
p99_val = wide["Global_Sales"].quantile(0.99)
ax.axvline(median_val, color="steelblue", linestyle="--", linewidth=1.5,
           label=f"Median: {median_val:.2f}M")
ax.axvline(p99_val, color="tomato", linestyle="--", linewidth=1.5,
           label=f"99th pct: {p99_val:.2f}M")
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig("outputs/5_sales_distribution.png", dpi=DPI)
plt.close(fig)
print("    Saved: outputs/5_sales_distribution.png")

print("\n=== All outputs saved to outputs/ ===")
