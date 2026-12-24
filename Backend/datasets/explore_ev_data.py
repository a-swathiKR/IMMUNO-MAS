
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = (
    BASE_DIR / "data" / "processed" /
    "automotive" / "ev_india_processed.csv"
)

df = pd.read_csv(file_path)

print("\n--- INDIA: AVAILABLE YEARS ---")
print(sorted(df["year"].unique()))

print("\n--- INDIA: PARAMETERS ---")
print(df.groupby("parameter").size())

print("\n--- INDIA: POWERTRAINS ---")
print(df.groupby("powertrain").size())

print("\n--- INDIA: SALES DATA ---")
sales = df[df["parameter"] == "EV sales"]

print(sales[
    ["category", "year", "powertrain", "unit", "value"]
].sort_values(["category", "year", "powertrain"]).to_string(index=False))

print("\n--- INDIA: SALES SHARE ---")
share = df[df["parameter"] == "EV sales share"]

print(share[
    ["category", "year", "powertrain", "unit", "value"]
].sort_values(["category", "year"]).to_string(index=False))

print("\n--- INDIA: STOCK DATA ---")
stock = df[df["parameter"] == "EV stock"]

print(stock[
    ["category", "year", "powertrain", "unit", "value"]
].sort_values(["category", "year", "powertrain"]).to_string(index=False))

print("\n--- AVAILABLE MODES ---")
print(df["mode"].value_counts())

print("\n--- SALES BY MODE AND POWERTRAIN ---")

sales = df[df["parameter"] == "EV sales"]

print(
    sales[
        ["category", "year", "mode", "powertrain", "unit", "value"]
    ].sort_values(
        ["category", "year", "mode", "powertrain"]
    ).to_string(index=False)
)

print("\n--- INDIA SALES RECORDS FOR 2023 ---")

print(
    sales[
        (sales["year"] == 2023) &
        (sales["category"] == "Historical")
    ][
        ["region", "year", "mode", "powertrain", "unit", "value"]
    ].to_string(index=False)
)
