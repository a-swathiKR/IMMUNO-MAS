
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "fat_india_cleaned_features.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "market_adoption_summary.csv"
)

df = pd.read_csv(INPUT_FILE)

results = []

for col in df.columns:
    valid = df[col].dropna()
    total_valid = len(valid)

    yes_count = (valid == "Yes").sum()
    no_count = (valid == "No").sum()

    adoption_rate = (
        yes_count / total_valid * 100
        if total_valid else 0
    )

    results.append({
        "feature": col,
        "total_firms": len(df),
        "valid_responses": total_valid,
        "missing_responses": df[col].isna().sum(),
        "yes_count": yes_count,
        "no_count": no_count,
        "adoption_rate_percent": round(adoption_rate, 2)
    })

summary = pd.DataFrame(results)

summary.to_csv(OUTPUT_FILE, index=False)

print("\nMARKET ADOPTION SUMMARY")
print("=======================")
print(summary.to_string(index=False))

print("\nSaved:", OUTPUT_FILE)
