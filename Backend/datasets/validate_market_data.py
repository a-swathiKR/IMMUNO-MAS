
import csv
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data" / "raw" / "enterprise_ai_market_india.csv"
)

required_columns = [
    "metric",
    "metric_value",
    "unit",
    "geography",
    "year",
    "sample_size",
    "source"
]

with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    missing_columns = [
        col for col in required_columns
        if col not in (reader.fieldnames or [])
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    rows = list(reader)

print("Dataset:", DATA_FILE.name)
print("Total records:", len(rows))

for row in rows:
    if not row["metric"] or not row["source"]:
        print("Warning: Missing metric or source:", row)

    try:
        float(row["metric_value"])
        int(row["year"])
    except ValueError:
        print("Invalid numerical value:", row)

print("Dataset validation completed.")
