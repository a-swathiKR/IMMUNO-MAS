
import json
from pathlib import Path
from typing import Any


class FirmAdoptionRiskProcessor:
    """
    Analyses World Bank Firm Adoption of Technology Survey data
    to identify potential enterprise technology adoption risks.
    """

    def __init__(self):
        self.data_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "processed"
            / "product_market_insights.json"
        )

    def load_data(self) -> dict[str, Any]:
        """Load processed World Bank firm adoption insights."""

        if not self.data_path.exists():
            raise FileNotFoundError(
                f"World Bank insights not found: {self.data_path}"
            )

        with open(self.data_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def analyse_adoption_risk(self) -> dict[str, Any]:
        """
        Analyse overall technology adoption rates and
        survey response coverage.
        """

        data = self.load_data()

        adoption_data = data.get("overall_adoption", {})

        if not adoption_data:
            raise ValueError(
                "No overall_adoption data found in the processed dataset."
            )

        risk_indicators = []
        coverage_indicators = []

        for code, details in adoption_data.items():

            feature_name = details.get("feature_name", code)
            rate = details.get("adoption_rate_percent")

            valid = details.get("valid_responses", 0)
            missing = details.get("missing_responses", 0)

            # Analyse survey coverage even if adoption rate is unavailable.
            total = valid + missing

            missing_ratio = (
                (missing / total) * 100
                if total > 0
                else 0
            )

            if missing_ratio >= 50:
                coverage_warning = "HIGH"
            elif missing_ratio >= 20:
                coverage_warning = "MEDIUM"
            else:
                coverage_warning = "LOW"

            coverage_indicators.append({
                "feature_code": code,
                "technology": feature_name,
                "valid_responses": valid,
                "missing_responses": missing,
                "missing_response_percent": round(
                    missing_ratio, 2
                ),
                "coverage_warning": coverage_warning
            })

            # Skip adoption classification when no valid rate exists.
            if rate is None or valid == 0:
                continue

            try:
                rate = float(rate)
            except (TypeError, ValueError):
                continue

            if not 0 <= rate <= 100:
                continue

            # Preliminary adoption-risk screening thresholds.
            if rate < 10:
                risk_level = "HIGH"
                observation = (
                    "Very low observed adoption may indicate "
                    "enterprise adoption barriers."
                )

            elif rate < 25:
                risk_level = "MEDIUM"
                observation = (
                    "Moderate observed adoption may indicate "
                    "challenges to wider enterprise implementation."
                )

            else:
                risk_level = "LOW"
                observation = (
                    "Relatively higher observed adoption indicates "
                    "greater existing technology uptake."
                )

            risk_indicators.append({
                "feature_code": code,
                "technology": feature_name,
                "adoption_rate_percent": round(rate, 2),
                "valid_responses": valid,
                "missing_responses": missing,
                "risk_level": risk_level,
                "observation": observation
            })

        if not risk_indicators:
            raise ValueError(
                "No valid adoption indicators were found."
            )

        high_risk_count = sum(
            item["risk_level"] == "HIGH"
            for item in risk_indicators
        )

        medium_risk_count = sum(
            item["risk_level"] == "MEDIUM"
            for item in risk_indicators
        )

        low_risk_count = sum(
            item["risk_level"] == "LOW"
            for item in risk_indicators
        )

        return {
            "dataset": data.get(
                "data_quality", {}
            ).get(
                "dataset",
                "World Bank Firm Adoption of Technology Survey"
            ),

            "dataset_status": data.get(
                "data_status",
                "UNKNOWN"
            ),

            "analysis_type": (
                "Enterprise Technology Adoption Risk Analysis"
            ),

            "total_observations": data.get(
                "data_quality", {}
            ).get("total_observations", 0),

            "survey_period": data.get(
                "data_quality", {}
            ).get("survey_period", "Not specified"),

            "total_indicators": len(risk_indicators),

            "risk_summary": {
                "high_risk_indicators": high_risk_count,
                "medium_risk_indicators": medium_risk_count,
                "low_risk_indicators": low_risk_count
            },

            "risk_indicators": risk_indicators,

            "data_coverage_analysis": {
                "total_features_analysed": len(
                    coverage_indicators
                ),
                "coverage_indicators": coverage_indicators
            },

            "data_limitation": (
                "Low adoption is a contextual screening indicator, "
                "not direct evidence of product failure or financial risk. "
                "Missing responses indicate limited survey coverage "
                "and must not be interpreted as non-adoption. "
                "Risk thresholds are preliminary and require validation."
            )
        }


if __name__ == "__main__":

    processor = FirmAdoptionRiskProcessor()

    try:
        result = processor.analyse_adoption_risk()

        print("\nWORLD BANK FIRM ADOPTION RISK ANALYSIS")
        print("=" * 60)

        print(json.dumps(result, indent=4))

        print("\nANALYSIS COMPLETED SUCCESSFULLY")

    except (FileNotFoundError, ValueError, json.JSONDecodeError) as error:
        print("\nANALYSIS FAILED")
        print(f"Error: {error}")

    except Exception as error:
        print("\nUNEXPECTED ERROR")
        print(f"Error: {error}")
