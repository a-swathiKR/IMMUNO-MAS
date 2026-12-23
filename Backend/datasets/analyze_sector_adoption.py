
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

input_file = BASE_DIR / "data" / "raw" / "fat_india_disclosure.csv"
output_dir = BASE_DIR / "data" / "processed"

df = pd.read_csv(input_file)

# Technology adoption features
features = [
    "b8a4",
    "b8a5",
    "b11a5",
    "c7_1b5",
    "c8_4b4",
    "c7_5b6"
]

# Grouping variables
group_columns = [
    "s1a_rev",
    "s1b",
    "s2e"
]

# Convert responses into Yes/No
for col in features:
    df[col] = df[col].replace({
        1: "Yes",
        2: "No",
        -9: pd.NA,
        -7: pd.NA
    })

results = []

for group_col in group_columns:

    print("\nANALYSIS BY:", group_col)
    print("=" * 50)

    for group_name, group_data in df.groupby(group_col):

        for feature in features:

            valid = group_data[feature].dropna()

            yes_count = (valid == "Yes").sum()
            no_count = (valid == "No").sum()

            valid_count = len(valid)

            rate = (
                yes_count / valid_count * 100
                if valid_count > 0 else 0
            )

            results.append({
                "group_type": group_col,
                "group": group_name,
                "feature": feature,
                "total_firms": len(group_data),
                "valid_responses": valid_count,
                "yes_count": yes_count,
                "no_count": no_count,
                "adoption_rate_percent": round(rate, 2)
            })

            print(
                f"{group_name} | {feature} | "
                f"Adoption: {rate:.2f}% "
                f"({yes_count}/{valid_count})"
            )

output_dir.mkdir(parents=True, exist_ok=True)

result_df = pd.DataFrame(results)

output_file = output_dir / "sector_adoption_analysis.csv"
result_df.to_csv(output_file, index=False)

print("\nAnalysis completed!")
print("Saved:", output_file)
