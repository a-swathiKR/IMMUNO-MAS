import time
import csv
from pathlib import Path
from agents.base_agent import BaseAgent
from agents.ev_risk_processor import analyze_ev_market_risks

class RiskAnalyst(BaseAgent):
    """Risk analyst agent; the same implementation can serve as a backup."""
    RENEWABLE_DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "renewable"
    / "renewable_energy_india.csv"
    )

    def __init__(self, agent_id: str = "RA-01", name: str = "Risk Analyst"):
        super().__init__(agent_id, name)

    def _load_renewable_dataset(self):
        """Load India renewable-energy historical data."""

        try:
            records = []

            with open(
                self.RENEWABLE_DATASET_PATH,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                reader = csv.DictReader(file)

                for row in reader:
                    if not row.get("Value", "").strip():
                        continue

                    records.append({
                        "country": row["Country"],
                        "state": row["State"],
                        "year": int(row["Year"]),
                        "category": row["Category"],
                        "subcategory": row["Subcategory"],
                        "variable": row["Variable"],
                        "unit": row["Unit"],
                        "value": float(row["Value"].replace(",", "")),
                    })

            if not records:
                return None, "EMPTY_DATASET"

            return records, "LOADED"

        except FileNotFoundError:
            return None, "DATASET_NOT_FOUND"

        except (ValueError, KeyError) as error:
            return None, f"INVALID_DATA: {error}"

        except Exception as error:
            return None, f"LOAD_ERROR: {error}"

    def _analyze_renewable_risks(self):
        """Analyse historical renewable-energy sector risk indicators."""

        records, status = self._load_renewable_dataset()

        if records is None:
            return {
                "data_status": status,
                "risk_level": "not_scored",
                "risk_indicators": [],
                "limitations": "Renewable-energy dataset could not be loaded."
            }

        indicators = []

        categories = [
            "Capacity",
            "Electricity generation",
            "Power sector emissions"
        ]

        for category in categories:

            category_records = [
                row for row in records
                if row["category"].strip().lower() == category.lower()
            ]

            if not category_records:
                continue

            groups = {}

            for row in category_records:
                key = (
                    row["subcategory"],
                    row["variable"],
                    row["unit"]
                )
                groups.setdefault(key, []).append(row)

            for (subcategory, variable, unit), rows in groups.items():

                yearly_values = {}

                for row in rows:
                    yearly_values[row["year"]] = row["value"]

                years = sorted(yearly_values)

                if len(years) < 2:
                    continue

                first_year = years[0]
                latest_year = years[-1]

                first_value = yearly_values[first_year]
                latest_value = yearly_values[latest_year]

                change_percent = None

                if first_value != 0:
                    change_percent = round(
                        ((latest_value - first_value) / abs(first_value)) * 100,
                        2
                    )

                indicators.append({
                    "category": category,
                    "subcategory": subcategory,
                    "variable": variable,
                    "unit": unit,
                    "first_year": first_year,
                    "latest_year": latest_year,
                    "first_value": first_value,
                    "latest_value": latest_value,
                    "change_percent": change_percent,
                    "years_available": len(years)
                })

        # IMPORTANT: This return is outside BOTH loops.
        return {
            "data_status": "RENEWABLE_RISK_EVIDENCE_AVAILABLE",
            "country": "India",
            "latest_year": max(row["year"] for row in records),
            "record_count": len(records),
            "risk_level": "not_scored",
            "risk_indicators": indicators,
            "limitations": (
                "Historical India-level sector indicators only. "
                "These indicators do not establish company-specific "
                "financial, operational or regulatory risk."
            )
        }
    def analyze_product_risk(self, product_profile: dict):
        """Identify preliminary risk areas from the confirmed product profile."""
        start_time = time.perf_counter()
        product_name = product_profile.get("product_name", "Unnamed product")
            # EV / Automotive market-related risk analysis
        if product_profile.get("domain") == "automotive":

            self.log_behavior(
                action="ev_risk_analysis_started",
                target=product_name,
                details={
                    "agent": self.agent_id,
                    "target_market": product_profile.get("target_market"),
                },
            )

            analysis = analyze_ev_market_risks(
                target_region=product_profile.get("target_market")
            )

            elapsed = round(
                time.perf_counter() - start_time, 6
            )

            self.log_behavior(
                action="ev_risk_analysis_completed",
                target="PM-01",
                details={
                    "product_name": product_name,
                    "data_status": analysis.get("data_status"),
                    "product_region": analysis.get("product_region"),
                    "response_time": elapsed,
                },
            )

            return {
                "agent": self.agent_id,
                "analysis": analysis,
                "response_time": elapsed,
            }
        if product_profile.get("domain") == "renewable_energy":
            analysis = self._analyze_renewable_risks()
            elapsed = round(time.perf_counter() - start_time, 6)

            self.log_behavior(
                action="product_risk_analysis_completed",
                target=product_name,
                details={"response_time": elapsed},
            )

            return {
                "agent": self.agent_id,
                "analysis": analysis,
                "response_time": elapsed,
            }
        risk_areas = product_profile.get("risk_assessment_directions", [])
        self.log_behavior(action="product_risk_analysis_started", target=product_name)
        analysis = {
            "product_name": product_name,
            "identified_risk_areas": risk_areas,
            "risk_level": "not_scored",
            "risk_alert": None,
            "assessment": "Potential risk areas identified from the confirmed product profile; severity and likelihood require evidence-based assessment.",
            "data_status": "PROFILE_BASED_PRELIMINARY",
            "limitations": "No verified company, regulatory, security testing or incident dataset was queried. Risk severity is not quantified.",
        }
        elapsed = round(time.perf_counter() - start_time, 6)
        self.log_behavior(action="product_risk_analysis_completed", target="PM-01", details={"product_name": product_name, "response_time": elapsed})
        return {"agent": self.agent_id, "analysis": analysis, "response_time": elapsed}

    def analyze_risk(self):
        start_time = time.perf_counter()

        self.log_behavior(
            action="risk_analysis_started",
            target="Portfolio Data",
        )

        risk_data = {
            "risk_level": "moderate",
            "portfolio_exposure": "acceptable",
            "risk_alert": False,
        }

        response_time = round(time.perf_counter() - start_time, 6)

        self.log_behavior(
            action="risk_analysis_completed",
            target="PM-01",
            details={
                "risk_data": risk_data,
                "response_time": response_time,
            },
        )

        return {
            "agent": self.agent_id,
            "analysis": risk_data,
            "response_time": response_time,
        }
