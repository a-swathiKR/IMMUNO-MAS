
"""
EV Risk Processor
-----------------
Calculates historical EV market-related risk indicators
from the processed IEA EV sales dataset.

This module performs data analysis only.
It does not make investment decisions or assign
unvalidated risk severity scores.
"""

import csv
import statistics
from pathlib import Path
from collections import defaultdict


EV_DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "automotive"
    / "ev_market_sales_summary.csv"
)

# These are aggregate regions, not individual countries.
AGGREGATE_REGIONS = {
    "World",
    "Europe",
    "EU27",
    "Rest of the world",
}


def load_ev_dataset():
    """Load and validate the processed EV sales dataset."""

    required_columns = {
        "region",
        "year",
        "mode",
        "powertrain",
        "unit",
        "value",
    }

    try:
        records = []

        with open(
            EV_DATASET_PATH,
            "r",
            newline="",
            encoding="utf-8-sig",
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                return None, "EMPTY_DATASET"

            missing = required_columns - set(reader.fieldnames)

            if missing:
                return None, f"MISSING_COLUMNS: {sorted(missing)}"

            for row in reader:
                try:
                    record = {
                        "region": row["region"].strip(),
                        "year": int(row["year"]),
                        "mode": row["mode"].strip(),
                        "powertrain": row["powertrain"].strip(),
                        "unit": row["unit"].strip(),
                        "value": float(row["value"]),
                    }

                    if not record["region"]:
                        continue

                    if record["value"] < 0:
                        return None, "INVALID_NEGATIVE_SALES"

                    records.append(record)

                except (ValueError, TypeError):
                    return None, "INVALID_RECORD"

        if not records:
            return None, "EMPTY_DATASET"

        return records, "LOADED"

    except FileNotFoundError:
        return None, "DATASET_NOT_FOUND"

    except Exception as error:
        return None, f"LOAD_ERROR: {error}"


def calculate_sales_growth(yearly_sales):
    """Calculate year-over-year sales growth."""

    years = sorted(yearly_sales)

    growth_records = []

    for index in range(1, len(years)):
        previous_year = years[index - 1]
        current_year = years[index]

        previous_sales = yearly_sales[previous_year]
        current_sales = yearly_sales[current_year]

        # Do not calculate growth across missing years.
        if current_year != previous_year + 1:
            continue

        if previous_sales <= 0:
            continue

        growth = (
            (current_sales - previous_sales)
            / previous_sales
        ) * 100

        growth_records.append({
            "year": current_year,
            "previous_year": previous_year,
            "growth_percent": round(growth, 2),
        })

    return growth_records


def calculate_concentration(records, dimension):
    """
    Calculate the percentage share of each category
    in the latest available year.
    """

    if not records:
        return None

    latest_year = max(row["year"] for row in records)

    latest_records = [
        row for row in records
        if row["year"] == latest_year
    ]

    totals = defaultdict(float)

    for row in latest_records:
        totals[row[dimension]] += row["value"]

    grand_total = sum(totals.values())

    if grand_total <= 0:
        return {
            "year": latest_year,
            "total_sales": grand_total,
            "shares": [],
            "status": "NO_POSITIVE_SALES",
        }

    shares = []

    for category, value in sorted(
        totals.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        shares.append({
            "category": category,
            "sales": round(value, 2),
            "share_percent": round(
                (value / grand_total) * 100, 2
            ),
        })

    return {
        "year": latest_year,
        "total_sales": round(grand_total, 2),
        "shares": shares,
        "status": "CALCULATED",
    }


def analyze_ev_market_risks(target_region=None):
    """
    Calculate historical EV market-related indicators.

    target_region:
        Optional country or region, e.g. India.
        Defaults to World when available.
    """

    records, status = load_ev_dataset()

    if records is None:
        return {
            "analysis_type": "EV_MARKET_RISK",
            "data_status": status,
            "risk_level": "not_scored",
            "risk_indicators": [],
        }

    available_regions = sorted({
        row["region"] for row in records
    })

    if target_region in available_regions:
        selected_region = target_region

    elif "World" in available_regions:
        selected_region = "World"

    else:
        selected_region = available_regions[0]

    region_records = [
        row for row in records
        if row["region"] == selected_region
    ]

    # Aggregate total sales for each year.
    yearly_sales = defaultdict(float)

    for row in region_records:
        yearly_sales[row["year"]] += row["value"]

    years = sorted(yearly_sales)

    growth_records = calculate_sales_growth(yearly_sales)

    growth_values = [
        item["growth_percent"]
        for item in growth_records
    ]

    # Indicator 1: Historical sales trend.
    if growth_records:
        sales_growth = {
            "latest_year": growth_records[-1]["year"],
            "latest_growth_percent":
                growth_records[-1]["growth_percent"],
            "annual_growth_records": growth_records,
        }
    else:
        sales_growth = {
            "status": "INSUFFICIENT_CONSECUTIVE_DATA",
            "annual_growth_records": [],
        }

    # Indicator 2: Volatility of annual growth.
    if len(growth_values) >= 2:
        sales_volatility = {
            "standard_deviation_percent": round(
                statistics.pstdev(growth_values), 2
            ),
            "growth_observations": len(growth_values),
            "method": "POPULATION_STANDARD_DEVIATION",
        }
    else:
        sales_volatility = {
            "status": "INSUFFICIENT_GROWTH_OBSERVATIONS",
        }

    # Indicator 3: Powertrain concentration.
    powertrain_concentration = calculate_concentration(
        region_records,
        "powertrain",
    )

    # Indicator 4: Vehicle-mode concentration.
    vehicle_mode_concentration = calculate_concentration(
        region_records,
        "mode",
    )

    # Indicator 5: Country-level regional distribution.
    # Aggregate regions are excluded to avoid double-counting.
    country_records = [
        row for row in records
        if row["region"] not in AGGREGATE_REGIONS
    ]

    regional_distribution = calculate_concentration(
        country_records,
        "region",
    )

    indicators = [
        {
            "name": "EV annual sales growth",
            "result": sales_growth,
        },
        {
            "name": "EV sales growth volatility",
            "result": sales_volatility,
        },
        {
            "name": "Powertrain concentration",
            "result": powertrain_concentration,
        },
        {
            "name": "Vehicle-mode concentration",
            "result": vehicle_mode_concentration,
        },
        {
            "name": "Reported country-level sales distribution",
            "result": regional_distribution,
        },
    ]

    return {
        "analysis_type": "EV_MARKET_RISK",
        "data_status": "EV_HISTORICAL_DATA_AVAILABLE",
        "product_region": selected_region,
        "available_regions": available_regions,
        "data_coverage": {
            "first_year": min(years),
            "latest_year": max(years),
            "years_available": len(years),
            "record_count": len(region_records),
            "unit": "Vehicles",
        },
        "risk_level": "not_scored",
        "risk_score": None,
        "risk_alert": None,
        "risk_indicators": indicators,
        "limitations": [
            "Analysis uses historical EV sales data only.",
            "Historical sales trends do not establish "
            "company-specific financial or operational risk.",
            "Sales growth volatility is descriptive, "
            "not a validated risk threshold.",
            "Country-level distribution excludes aggregate "
            "regions and represents reported regions only.",
            "No future sales forecasts are included.",
        ],
    }
