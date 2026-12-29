
import time
import csv
from pathlib import Path

from agents.base_agent import BaseAgent
from agents.ev_risk_processor import analyze_ev_market_risks
from agents.firm_adoption_risk_processor import FirmAdoptionRiskProcessor


class RiskAnalyst(BaseAgent):
    """
    Risk Analyst agent.

    Supports:
    1. Electric Vehicle market risk analysis.
    2. Renewable energy sector risk analysis.
    3. Enterprise technology adoption risk analysis.
    4. Preliminary product-profile risk analysis.
    """

    RENEWABLE_DATASET_PATH = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
        / "renewable"
        / "renewable_energy_india.csv"
    )

    def __init__(
        self,
        agent_id: str = "RA-01",
        name: str = "Risk Analyst"
    ):
        super().__init__(agent_id, name)

        self.firm_adoption_processor = FirmAdoptionRiskProcessor()

    # --------------------------------------------------
    # PRODUCT DOMAIN IDENTIFICATION
    # --------------------------------------------------

    def _identify_product_domain(self, product_profile: dict) -> str:
        """
        Identify the product domain using the explicit domain
        field when available, otherwise use its category.
        """

        explicit_domain = str(
            product_profile.get("domain", "")
        ).strip().lower()

        if explicit_domain:
            return explicit_domain

        category = str(
            product_profile.get(
                "product_category_suggestion", ""
            )
        ).strip().lower()

        product_name = str(
            product_profile.get("product_name", "")
        ).strip().lower()

        combined = f"{category} {product_name}"

        # Electric vehicle / automotive products
        if any(keyword in combined for keyword in [
            "automotive",
            "electric vehicle",
            "electric mobility",
            "ev",
            "vehicle"
        ]):
            return "automotive"

        # Renewable energy products
        if any(keyword in combined for keyword in [
            "renewable energy",
            "solar energy",
            "wind energy",
            "clean energy",
            "green energy"
        ]):
            return "renewable_energy"

        # Enterprise technology and software products
        if any(keyword in combined for keyword in [
            "enterprise",
            "artificial intelligence",
            "ai software",
            "automation",
            "business process",
            "software",
            "technology"
        ]):
            return "enterprise_technology"

        return "general"

    # --------------------------------------------------
    # RENEWABLE ENERGY DATASET
    # --------------------------------------------------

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
                        "value": float(
                            row["Value"].replace(",", "")
                        )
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
        """Analyse historical renewable-energy sector indicators."""

        records, status = self._load_renewable_dataset()

        if records is None:
            return {
                "data_status": status,
                "risk_level": "not_scored",
                "risk_indicators": [],
                "limitations": (
                    "Renewable-energy dataset could not be loaded."
                )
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
                if row["category"].strip().lower()
                == category.lower()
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
                        (
                            (latest_value - first_value)
                            / abs(first_value)
                        ) * 100,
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

        return {
            "data_status": "RENEWABLE_RISK_EVIDENCE_AVAILABLE",
            "country": "India",
            "latest_year": max(
                row["year"] for row in records
            ),
            "record_count": len(records),
            "risk_level": "not_scored",
            "risk_indicators": indicators,
            "limitations": (
                "Historical India-level sector indicators only. "
                "These indicators do not establish company-specific "
                "financial, operational or regulatory risk."
            )
        }

    # --------------------------------------------------
    # WORLD BANK FIRM ADOPTION DATASET
    # --------------------------------------------------

    def _analyze_firm_adoption_risks(self):
        """Analyse World Bank enterprise technology adoption risks."""

        return self.firm_adoption_processor.analyse_adoption_risk()

    # --------------------------------------------------
    # PRODUCT-SPECIFIC RISK ANALYSIS
    # --------------------------------------------------

    def analyze_product_risk(self, product_profile: dict):
        """
        Select the appropriate risk processor based on
        the product's domain or category.
        """

        start_time = time.perf_counter()

        product_name = product_profile.get(
            "product_name",
            "Unnamed product"
        )

        product_domain = self._identify_product_domain(
            product_profile
        )

        self.log_behavior(
            action="product_risk_analysis_started",
            target=product_name,
            details={
                "agent": self.agent_id,
                "product_domain": product_domain
            }
        )

        # ----------------------------------------------
        # 1. ELECTRIC VEHICLE RISK ANALYSIS
        # ----------------------------------------------

        if product_domain == "automotive":

            analysis = analyze_ev_market_risks(
                target_region=product_profile.get(
                    "target_market"
                )
            )

            action = "ev_risk_analysis_completed"

        # ----------------------------------------------
        # 2. RENEWABLE ENERGY RISK ANALYSIS
        # ----------------------------------------------

        elif product_domain == "renewable_energy":

            analysis = self._analyze_renewable_risks()

            action = "renewable_risk_analysis_completed"

        # ----------------------------------------------
        # 3. ENTERPRISE TECHNOLOGY RISK ANALYSIS
        # ----------------------------------------------

        elif product_domain == "enterprise_technology":

            analysis = self._analyze_firm_adoption_risks()

            analysis["product_name"] = product_name

            analysis["product_category"] = (
                product_profile.get(
                    "product_category_suggestion"
                )
            )

            analysis["target_market"] = (
                product_profile.get("target_market")
            )

            action = "firm_adoption_risk_analysis_completed"

        # ----------------------------------------------
        # 4. GENERAL PRODUCT RISK ANALYSIS
        # ----------------------------------------------

        else:

            risk_areas = product_profile.get(
                "risk_assessment_directions",
                []
            )

            analysis = {
                "product_name": product_name,
                "identified_risk_areas": risk_areas,
                "risk_level": "not_scored",
                "risk_alert": None,
                "assessment": (
                    "Potential risk areas identified from the "
                    "confirmed product profile. Severity and "
                    "likelihood require evidence-based assessment."
                ),
                "data_status": "PROFILE_BASED_PRELIMINARY",
                "limitations": (
                    "No verified company, regulatory, security "
                    "testing or incident dataset was queried. "
                    "Risk severity is not quantified."
                )
            }

            action = "profile_based_risk_analysis_completed"

        elapsed = round(
            time.perf_counter() - start_time,
            6
        )

        self.log_behavior(
            action=action,
            target=product_name,
            details={
                "product_domain": product_domain,
                "data_status": analysis.get("data_status"),
                "response_time": elapsed
            }
        )

        self.log_behavior(
            action="product_risk_analysis_completed",
            target=product_name,
            details={
                "product_domain": product_domain,
                "response_time": elapsed
            }
        )

        return {
            "agent": self.agent_id,
            "product_domain": product_domain,
            "analysis": analysis,
            "response_time": elapsed
        }

    # --------------------------------------------------
    # PORTFOLIO RISK ANALYSIS
    # --------------------------------------------------

    def analyze_risk(self):

        start_time = time.perf_counter()

        self.log_behavior(
            action="risk_analysis_started",
            target="Portfolio Data"
        )

        risk_data = {
            "risk_level": "moderate",
            "portfolio_exposure": "acceptable",
            "risk_alert": False
        }

        response_time = round(
            time.perf_counter() - start_time,
            6
        )

        self.log_behavior(
            action="risk_analysis_completed",
            target="PM-01",
            details={
                "risk_data": risk_data,
                "response_time": response_time
            }
        )

        return {
            "agent": self.agent_id,
            "analysis": risk_data,
            "response_time": response_time
        }
