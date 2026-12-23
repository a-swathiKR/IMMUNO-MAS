
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

input_file = BASE_DIR / "data" / "raw" / "fat_india_disclosure.csv"
output_file = BASE_DIR / "data" / "processed" / "firm_feature_summary.csv"

df = pd.read_csv(input_file)

features = [
    "a5a",
    "s7",
    "s1a_rev",
    "s1b",
    "s2e",
    "a6"
]

print("FIRM FEATURE INSPECTION")
print("=" * 50)
print("Total firms:", len(df))

summary = []

for col in features:
    print(f"\nVariable: {col}")

    if col not in df.columns:
        print("Column not found!")
        continue

    print("Data type:", df[col].dtype)
    print("Missing values:", df[col].isna().sum())
    print("Unique values:", df[col].nunique())

    print("\nValue counts:")
    print(df[col].value_counts(dropna=False).head(20))

    summary.append({
        "variable": col,
        "data_type": str(df[col].dtype),
        "unique_values": df[col].nunique(),
        "missing_values": df[col].isna().sum()
    })

output_file.parent.mkdir(parents=True, exist_ok=True)

pd.DataFrame(summary).to_csv(output_file, index=False)

print("\nInspection completed.")
print("Summary saved to:", output_file)
