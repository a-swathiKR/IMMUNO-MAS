
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed" /
    "automotive" / "ev_all_processed.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "automotive"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Focus on historical EV market data
historical = df[df["category"] == "Historical"].copy()

# Exclude overall EV aggregates when calculating
# vehicle-type-level market figures
vehicle_modes = ["Cars", "Buses", "Vans", "Trucks"]

sales = historical[
    (historical["parameter"] == "EV sales") &
    (historical["mode"].isin(vehicle_modes))
].copy()

# Aggregate only within matching dimensions
sales_summary = (
    sales.groupby(
        ["region", "year", "mode", "powertrain", "unit"],
        as_index=False
    )["value"].sum()
)

# Save cleaned market-level sales data
output_file = OUTPUT_DIR / "ev_market_sales_summary.csv"
sales_summary.to_csv(output_file, index=False)

print("EV market sales summary created!")
print("Total records:", len(sales_summary))
print("Saved to:", output_file)

print("\nSample records:")
print(sales_summary.head(15).to_string(index=False))
