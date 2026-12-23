
import json
import time
from pathlib import Path

from agents.base_agent import BaseAgent

class MarketAnalyst(BaseAgent):
    """
    Product-agnostic Market Analyst.

    Uses the confirmed product profile to identify relevant indicators
    from available datasets. Does not treat unrelated indicators as
    evidence of product demand.
    """

    DATASET_PATH = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
        / "product_market_insights.json"
    )

    # Each indicator is included only when the product profile
    # contains relevant terms.
    INDICATOR_RULES = {
        "b8a4": [
            "software", "workflow", "business process",
            "process automation", "enterprise platform",
            "business platform", "document processing"
        ],
        "b8a5": [
            "erp", "enterprise resource planning",
            "inventory management", "supply chain",
            "enterprise resource", "operations management"
        ],
        "b11a5": [
            "big data", "data analytics", "data analysis",
            "predictive analytics", "data-driven"
        ],
        "c7_1b5": [
            "chatbot", "chatbots", "customer support automation",
            "conversational ai", "virtual assistant"
        ],
        # This survey variable is specifically about credit approvals.
        "c8_4b4": [
            "credit approval", "credit scoring",
            "loan approval", "lending decision",
            "credit risk assessment"
        ],
        # This variable is specifically about advertising.
        "c7_5b6": [
            "advertising", "ad targeting",
            "marketing campaign", "marketing analytics"
        ],
    }

    def __init__(
        self,
        agent_id: str = "MA-01",
        name: str = "Market Analyst"
    ):
        super().__init__(agent_id, name)

    @staticmethod
    def _profile_text(product_profile: dict) -> str:
        """Combine relevant confirmed profile fields into searchable text."""

        fields = [
            "product_name",
            "description",
            "problem_statement",
            "problem",
            "product_category_suggestion",
            "purpose_summary",
            "target_market",
            "target_customers",
            "key_features",
            "capabilities",
            "market_research_directions",
        ]

        values = []

        for field in fields:
            value = product_profile.get(field)

            if isinstance(value, list):
                values.extend(str(item) for item in value)
            elif value:
                values.append(str(value))

        return " ".join(values).lower()

    def _load_dataset(self):
        """Load the processed dataset safely."""

        if not self.DATASET_PATH.exists():
            return None, "DATASET_NOT_FOUND"

        try:
            with open(self.DATASET_PATH, "r", encoding="utf-8") as file:
                return json.load(file), "LOADED"

        except (OSError, json.JSONDecodeError):
            return None, "DATASET_READ_ERROR"

    def _select_relevant_indicators(self, profile_text: str, dataset: dict):
        """Select only indicators supported by the product profile."""

        selected = {}

        overall = dataset.get("overall_adoption", {})

        for indicator, keywords in self.INDICATOR_RULES.items():
            matched_keywords = [
                keyword
                for keyword in keywords
                if keyword in profile_text
            ]

            if not matched_keywords:
                continue

            evidence = overall.get(indicator)

            if evidence is None:
                continue

            selected[indicator] = {
                **evidence,
                "matched_profile_terms": matched_keywords,
            }

        return selected

    @staticmethod
    def _filter_group_analysis(group_data, selected_indicators):
        """Keep only selected indicators in sector/size/state analysis."""

        result = {}

        for group_name, indicators in group_data.items():
            filtered = {
                indicator: indicators[indicator]
                for indicator in selected_indicators
                if indicator in indicators
            }

            if filtered:
                result[group_name] = filtered

        return result

    def analyze_product_market(self, product_profile: dict):
        start_time = time.perf_counter()

        product_name = product_profile.get(
            "product_name", "Unnamed product"
        )

        self.log_behavior(
            action="product_market_analysis_started",
            target=product_name,
        )

        dataset, load_status = self._load_dataset()

        base_analysis = {
            "product_name": product_name,
            "product_category": product_profile.get(
                "product_category_suggestion",
                "Not specified"
            ),
            "target_market": product_profile.get(
                "target_market", "Not specified"
            ),
            "target_customers": product_profile.get(
                "target_customers", "Not specified"
            ),
        }

        if dataset is None:
            analysis = {
                **base_analysis,
                "data_status": load_status,
                "assessment": (
                    "Product profile received, but market dataset "
                    "could not be loaded."
                ),
                "market_evidence": {},
                "limitations": [
                    "No dataset evidence is available.",
                    "Market demand and market trends have not been assessed."
                ],
            }

        else:
            profile_text = self._profile_text(product_profile)

            relevant = self._select_relevant_indicators(
                profile_text, dataset
            )

            data_quality = dataset.get("data_quality", {})

            if relevant:
                sector_data = self._filter_group_analysis(
                    dataset.get("sector_wise_analysis", {}),
                    relevant
                )
                firm_size_data = self._filter_group_analysis(
                    dataset.get("firm_size_analysis", {}),
                    relevant
                )
                state_data = self._filter_group_analysis(
                    dataset.get("state_wise_analysis", {}),
                    relevant
                )

                assessment = (
                    "Relevant enterprise technology adoption indicators "
                    "were identified from the available survey dataset."
                )

                data_status = "RELEVANT_DATASET_EVIDENCE_AVAILABLE"

            else:
                sector_data = {}
                firm_size_data = {}
                state_data = {}

                assessment = (
                    "The available dataset does not contain indicators "
                    "that directly match the submitted product profile. "
                    "Additional industry-specific market data is required."
                )

                data_status = "NO_RELEVANT_INDICATORS"

            limitations = [
                "The dataset is the World Bank Firm Adoption of Technology Survey.",
                "Survey period: 2021–2023.",
                "The current dataset contains observations from Tamil Nadu "
                "and Uttar Pradesh only.",
                "Survey adoption rates are not direct market-size, sales, "
                "revenue or customer-demand estimates.",
                "Missing responses are not treated as No.",
                "A null adoption rate means no valid responses were available.",
                "Some indicators describe specific technology uses and "
                "must not be generalized to all AI or software products."
            ]

            analysis = {
                **base_analysis,
                "data_status": data_status,
                "assessment": assessment,
                "market_evidence": {
                    "dataset": dataset.get("data_quality", {}).get(
                        "dataset"
                    ),
                    "survey_period": data_quality.get("survey_period"),
                    "total_observations": data_quality.get(
                        "total_observations"
                    ),
                    "overall_adoption": relevant,
                    "sector_wise_analysis": sector_data,
                    "firm_size_analysis": firm_size_data,
                    "state_wise_analysis": state_data,
                },
                "market_trend": "NOT_ASSESSED",
                "product_demand": "NOT_ASSESSED",
                "competitor_analysis": "NOT_ASSESSED",
                "limitations": limitations,
            }

        elapsed = round(time.perf_counter() - start_time, 6)

        self.log_behavior(
            action="product_market_analysis_completed",
            target="PM-01",
            details={
                "product_name": product_name,
                "data_status": analysis["data_status"],
                "response_time": elapsed,
            },
        )

        return {
            "agent": self.agent_id,
            "analysis": analysis,
            "response_time": elapsed,
        }

    def analyze_market(self):
        """
        Legacy general market-analysis method.

        This method remains separate from the dataset-backed
        product-specific analysis.
        """
        start_time = time.perf_counter()

        self.log_behavior(
            action="market_analysis_started",
            target="Market Data",
        )

        market_data = {
            "market_trend": "positive",
            "market_volatility": "moderate",
            "market_signal": "favorable",
            "data_status": "LEGACY_DEMO_OUTPUT",
        }

        response_time = round(
            time.perf_counter() - start_time, 6
        )

        self.log_behavior(
            action="market_analysis_completed",
            target="PM-01",
            details={
                "market_data": market_data,
                "response_time": response_time,
            },
        )

        return {
            "agent": self.agent_id,
            "analysis": market_data,
            "response_time": response_time,
        }