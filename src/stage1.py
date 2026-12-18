import pandas as pd

pd.set_option("display.max_columns", 50)

df = pd.read_csv("data/raw.csv")

# Shape
print("=== Shape ===")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

# Column names
print("\n=== Column Names ===")
print(df.columns.tolist())

# First 5 rows
print("\n=== Head (first 5 rows) ===")
print(df.head())

# Last 5 rows
print("\n=== Tail (last 5 rows) ===")
print(df.tail())

# 10 random rows
print("\n=== Sample (10 random rows, random_state=1) ===")
print(df.sample(10, random_state=1))

# Rank uniqueness and duplicate rows
print("\n=== Rank Uniqueness & Duplicates ===")
print(f"Is Rank unique: {df['Rank'].is_unique}")
print(f"Duplicate rows: {df.duplicated().sum()}")

# Earliest and latest Year
print("\n=== Year Range ===")
print(f"Earliest Year: {df['Year'].min()}")
print(f"Latest Year:   {df['Year'].max()}")

# Unique counts
print("\n=== Unique Counts ===")
print(f"Platform  : {df['Platform'].nunique()} unique values")
print(f"Genre     : {df['Genre'].nunique()} unique values")
print(f"Publisher : {df['Publisher'].nunique()} unique values")

# Missing values
print("\n=== Missing Values per Column ===")
print(df.isnull().sum())
