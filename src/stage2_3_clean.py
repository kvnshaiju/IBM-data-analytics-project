import pandas as pd

df = pd.read_csv("data/raw.csv")

# ── 1. Profile ────────────────────────────────────────────────────────────────
print("=== df.info() ===")
df.info()

print("\n=== df.describe() (numeric columns) ===")
print(df.describe())

# ── 2. Year distribution (focus on post-2016 counts) ─────────────────────────
print("\n=== Year distribution (all years, sorted) ===")
year_counts = df["Year"].value_counts().sort_index()
print(year_counts.to_string())

print("\n=== Counts for Year > 2016 ===")
print(year_counts[year_counts.index > 2016].to_string())

# ── 3. Clean ──────────────────────────────────────────────────────────────────

# Drop rows where Year is missing, then convert to int
df = df.dropna(subset=["Year"])
df["Year"] = df["Year"].astype(int)
print(f"\n=== After dropping missing Year rows ===")
print(f"Rows remaining: {len(df)}  (dropped {16598 - len(df)} rows)")

# Fill missing Publisher with "Unknown"
missing_pub_before = df["Publisher"].isnull().sum()
df["Publisher"] = df["Publisher"].fillna("Unknown")
print(f'\n=== Publisher nulls filled: {missing_pub_before} -> {df["Publisher"].isnull().sum()} ===')

# Verify regional sales sum matches Global_Sales
df["_sales_check"] = df["NA_Sales"] + df["EU_Sales"] + df["JP_Sales"] + df["Other_Sales"]
max_diff = (df["_sales_check"] - df["Global_Sales"]).abs().max()
print(f"\n=== Sales verification ===")
print(f"Max absolute difference (regional sum vs Global_Sales): {max_diff:.6f}")
df = df.drop(columns=["_sales_check"])

# ── 4. Save wide format ───────────────────────────────────────────────────────
df.to_csv("data/clean_wide.csv", index=False)
print(f"\n=== Saved data/clean_wide.csv ===")
print(f"Shape: {df.shape}")
print(f"Missing values:\n{df.isnull().sum().to_string()}")

# ── 5. Reshape to long format ─────────────────────────────────────────────────
id_cols = ["Rank", "Name", "Platform", "Year", "Genre", "Publisher", "Global_Sales"]
sales_cols = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]

df_long = pd.melt(
    df,
    id_vars=id_cols,
    value_vars=sales_cols,
    var_name="Region",
    value_name="Sales",
)

# Strip the "_Sales" suffix from region names
df_long["Region"] = df_long["Region"].str.replace("_Sales", "", regex=False)

df_long.to_csv("data/clean_long.csv", index=False)
print(f"\n=== Saved data/clean_long.csv ===")
print(f"Shape: {df_long.shape}")
print(f"Missing values:\n{df_long.isnull().sum().to_string()}")

print("\n=== Done ===")
