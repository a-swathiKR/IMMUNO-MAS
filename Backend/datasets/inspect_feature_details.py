
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILE = (
    BASE_DIR / "data" / "processed"
    / "fat_india_candidate_features.csv"
)

df = pd.read_csv(FILE)

print("FEATURE RESPONSE INSPECTION")
print("===========================")

for col in df.columns:
    print(f"\nVariable: {col}")
    print("Data type:", df[col].dtype)
    print("Response counts:")
    print(df[col].value_counts(dropna=False).sort_index())

    print("Non-missing:", df[col].notna().sum())
    print("Missing:", df[col].isna().sum())

print("\nInspection completed.")
