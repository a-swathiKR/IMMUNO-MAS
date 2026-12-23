
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "fat_india_disclosure.csv"

df = pd.read_csv(DATA_FILE, low_memory=False)

print("\nDATASET OVERVIEW")
print("----------------")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# AI-related variables identified from the survey codebook
candidate_features = [
    "ai_adopt1",
    "ai_b2a1",
    "ai_b2a2",
    "ai_b2a3",
    "ai_b2a5",
    "ai_e2",
    "ai_b4a2",
    "ai_b4a4"
]

print("\nAI-RELATED FEATURE CHECK")
print("------------------------")

available_features = [
    col for col in candidate_features if col in df.columns
]

missing_features = [
    col for col in candidate_features if col not in df.columns
]

print("Available features:", available_features)
print("Missing features:", missing_features)

if available_features:
    print("\nFEATURE SAMPLE")
    print(df[available_features].head())

    print("\nMISSING VALUE COUNT")
    print(df[available_features].isnull().sum())

    print("\nUNIQUE VALUES")
    for col in available_features:
        print(f"\n{col}:")
        print(df[col].value_counts(dropna=False).head(15))
else:
    print("No candidate features found. Check the CSV and codebook.")

print("\nFeature inspection completed.")
