
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILE = (
    BASE_DIR / "data" / "processed" /
    "automotive" / "ev_market_sales_summary.csv"
)

df = pd.read_csv(FILE)

print("TOTAL RECORDS:", len(df))

print("\n--- MODES ---")
print(df["mode"].value_counts())

print("\n--- POWERTRAINS ---")
print(df["powertrain"].value_counts())

print("\n--- YEARS ---")
print(df["year"].min(), "to", df["year"].max())

print("\n--- INDIA HISTORICAL SALES ---")
india = df[df["region"].str.lower() == "india"]

print(
    india[india["year"].isin([2022, 2023])]
    .to_string(index=False)
)

print("\n--- DUPLICATE GROUPS ---")
duplicates = df.duplicated(
    subset=["region", "year", "mode", "powertrain", "unit"]
).sum()

print("Duplicate groups:", duplicates)

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())
