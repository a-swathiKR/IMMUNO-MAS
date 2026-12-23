
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "fat_india_candidate_features.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Convert survey responses into readable labels.
# Unknown and not-applicable responses remain missing.
response_mapping = {
    1: "Yes",
    2: "No",
    -9: pd.NA,
    -7: pd.NA
}

for col in df.columns:
    df[col] = df[col].map(response_mapping)

print("CLEANED FEATURE SUMMARY")
print("=======================")

for col in df.columns:
    print(f"\n{col}")
    print(df[col].value_counts(dropna=False))

output_file = OUTPUT_DIR / "fat_india_cleaned_features.csv"
df.to_csv(output_file, index=False)

print("\nCleaned dataset saved:", output_file)
