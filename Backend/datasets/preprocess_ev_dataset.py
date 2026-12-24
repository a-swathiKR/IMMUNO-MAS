
import pandas as pd
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "automotive" / "IEA_Sales_Data.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "automotive"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(RAW_FILE)

print("Original dataset:", df.shape)

# 1. Standardize column names
df.columns = df.columns.str.strip().str.lower()

# 2. Remove unnecessary spaces from text columns
text_columns = [
    "region", "category", "parameter",
    "mode", "powertrain", "unit"
]

for col in text_columns:
    df[col] = df[col].astype(str).str.strip()

# 3. Convert numerical columns
df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")

# 4. Remove invalid records
df = df.dropna(subset=["region", "category", "parameter",
                       "year", "value"])

df = df[df["value"] >= 0]

df["year"] = df["year"].astype(int)

# 5. Remove duplicate records
df = df.drop_duplicates()

# 6. Separate historical and projected data
historical = df[df["category"] == "Historical"].copy()

steps = df[df["category"] == "Projection-STEPS"].copy()

aps = df[df["category"] == "Projection-APS"].copy()

# 7. Save processed datasets
df.to_csv(OUTPUT_DIR / "ev_all_processed.csv", index=False)

historical.to_csv(OUTPUT_DIR / "ev_historical.csv", index=False)

steps.to_csv(OUTPUT_DIR / "ev_projection_steps.csv", index=False)

aps.to_csv(OUTPUT_DIR / "ev_projection_aps.csv", index=False)

# 8. Generate India-specific dataset
india = df[df["region"].str.lower() == "india"].copy()

india.to_csv(OUTPUT_DIR / "ev_india_processed.csv", index=False)

print("\n--- PREPROCESSING COMPLETED ---")
print("All records:", len(df))
print("Historical:", len(historical))
print("STEPS projections:", len(steps))
print("APS projections:", len(aps))
print("India records:", len(india))

print("\nSaved files in:", OUTPUT_DIR)
