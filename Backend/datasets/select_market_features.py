
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "fat_india_disclosure.csv"

df = pd.read_csv(DATA_FILE, low_memory=False)

# Candidate variables identified from the matching survey documentation
candidate_features = [
    "b8a4",
    "b8a5",
    "b11a5",
    "c7_1b5",
    "c8_4b4",
    "c7_5b6"
]

# Check which variables actually exist in the CSV
available = [col for col in candidate_features if col in df.columns]
missing = [col for col in candidate_features if col not in df.columns]

print("\nDATASET OVERVIEW")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nAVAILABLE FEATURES:", available)
print("MISSING FEATURES:", missing)

if not available:
    print("\nNo matching variables found. Check column names.")
    raise SystemExit

# Inspect values before cleaning or encoding
print("\nFEATURE VALUE DISTRIBUTIONS")

for col in available:
    print(f"\n--- {col} ---")
    print(df[col].value_counts(dropna=False).head(20))

# Save selected raw columns for further investigation
output_dir = BASE_DIR / "data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

selected = df[available].copy()
output_file = output_dir / "fat_india_candidate_features.csv"
selected.to_csv(output_file, index=False)

print("\nCandidate feature file saved:", output_file)
print("Feature selection inspection completed.")
