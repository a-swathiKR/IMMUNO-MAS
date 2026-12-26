
import csv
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
    EV_DATASET_PATH = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
        / "automotive"
        / "ev_market_sales_summary.csv"
    )
    RENEWABLE_DATASET_PATH = (
       Path(__file__).resolve().parents[1]
       / "data"
       / "processed"
       / "renewable"
       / "renewable_energy_india.csv"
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

    
    def _load_ev_dataset(self):
        """Load historical EV sales data safely."""

        if not self.EV_DATASET_PATH.exists():
            return None, "EV_DATASET_NOT_FOUND"

        try:
            records = []

            with open(
                self.EV_DATASET_PATH,
                "r",
                encoding="utf-8",
                newline=""
            ) as file:
                reader = csv.DictReader(file)

                for row in reader:
                    records.append({
                        "region": row["region"],
                        "year": int(row["year"]),
                        "mode": row["mode"],
                        "powertrain": row["powertrain"],
                        "unit": row["unit"],
                        "value": float(row["value"]),
                    })

            return records, "LOADED"

        except (OSError, ValueError, KeyError):
            return None, "EV_DATASET_READ_ERROR"
        
    def _load_renewable_dataset(self):
        """Load processed renewable energy data safely."""

        if not self.RENEWABLE_DATASET_PATH.exists():
            return None, "RENEWABLE_DATASET_NOT_FOUND"

        try:
            records = []

            with open(
                self.RENEWABLE_DATASET_PATH,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:
                reader = csv.DictReader(file)

                for row in reader:
                    value = row.get("Value", "").strip()

                    if not value:
                        continue

                    records.append({
                        "country": row["Country"].strip(),
                        "state": row["State"].strip(),
                        "year": int(row["Year"]),
                        "category": row["Category"].strip(),
                        "subcategory": row["Subcategory"].strip(),
                        "variable": row["Variable"].strip(),
                        "unit": row["Unit"].strip(),
                        "value": float(value.replace(",", ""))
                    })

            return records, "LOADED"

        except (OSError, ValueError, KeyError, TypeError):
            return None, "RENEWABLE_DATASET_READ_ERROR"

    
    def _analyze_renewable_market(self, product_profile: dict, base_analysis: dict):
        """Analyze renewable-energy products using historical dataset evidence."""

        records, load_status = self._load_renewable_dataset()

        if records is None:
            return {
                **base_analysis,
                "data_status": load_status,
                "assessment": "Renewable energy dataset could not be loaded.",
                "market_evidence": {},
                "market_trend": "NOT_ASSESSED",
                "product_demand": "NOT_ASSESSED",
                "competitor_analysis": "NOT_ASSESSED",
                "limitations": ["Renewable energy dataset is unavailable."]
            }

        target_market = str(
            product_profile.get("target_market") or "India"
        ).strip()

        profile_text = self._profile_text(product_profile)

        # Identify the renewable technology requested.
        technologies = {
            "solar": ["solar"],
            "wind": ["wind"],
            "hydro": ["hydro"],
            "bioenergy": ["bioenergy", "bio energy", "biomass"]
        }

        selected_technologies = [
            technology
            for technology, keywords in technologies.items()
            if any(keyword in profile_text for keyword in keywords)
        ]

        renewable_records = []

        for row in records:
            if row["country"].lower() != target_market.lower():
                continue

            text = (
                row["variable"] + " " +
                row["subcategory"] + " " +
                row["subcategory"]
            ).lower()

            is_renewable = any(
                term in text
                for term in [
                    "solar", "wind", "hydro",
                    "bioenergy", "other renewables",
                    "renewables"
                ]
            )

            if not is_renewable:
                continue

            if selected_technologies and not any(
                technology in text
                for technology in selected_technologies
            ):
                continue

            renewable_records.append(row)

        if not renewable_records:
            return {
                **base_analysis,
                "data_status": "NO_RELEVANT_RENEWABLE_DATA",
                "assessment": "No matching renewable energy records were found.",
                "market_evidence": {},
                "market_trend": "NOT_ASSESSED",
                "product_demand": "NOT_ASSESSED",
                "competitor_analysis": "NOT_ASSESSED",
                "limitations": [
                    "No matching renewable energy records for the requested market."
                ]
            }

        # Keep different categories and measurement units separate.
        grouped_evidence = {}

        for row in renewable_records:
            key = (
                row["category"],
                row["variable"],
                row["unit"]
            )

            grouped_evidence.setdefault(key, []).append({
                "year": row["year"],
                "value": row["value"],
                "state": row["state"]
            })

        market_evidence = {
            f"{category} | {variable} | {unit}": sorted(
                values, key=lambda item: item["year"]
            )
            for (category, variable, unit), values
            in grouped_evidence.items()
        }

        latest_year = max(
            row["year"] for row in renewable_records
        )

        return {
            **base_analysis,
            "data_status": "RENEWABLE_HISTORICAL_DATA_AVAILABLE",
            "assessment": (
                "Historical renewable energy indicators were retrieved "
                "for the requested market."
            ),
            "market_evidence": market_evidence,
            "coverage": {
                "country": target_market,
                "latest_year": latest_year,
                "record_count": len(renewable_records),
                "technologies": sorted(set(
                    row["variable"] for row in renewable_records
                ))
            },
            "market_trend": "NOT_ASSESSED",
            "product_demand": "NOT_ASSESSED",
            "competitor_analysis": "NOT_ASSESSED",
            "limitations": [
                "Historical energy indicators do not directly measure product demand.",
                "Capacity, generation and emissions use different measurement units.",
                "Competitor analysis and future market predictions are not assessed."
            ]
        }

         

    def _analyze_automotive_market(
        self,
        product_profile: dict,
        base_analysis: dict
    ):
        """Analyze automotive products using historical IEA EV sales."""

        records, load_status = self._load_ev_dataset()

        if records is None:
            return {
                **base_analysis,
                "data_status": load_status,
                "assessment": "EV market dataset could not be loaded.",
                "market_evidence": {},
                "market_trend": "NOT_ASSESSED",
                "product_demand": "NOT_ASSESSED",
                "competitor_analysis": "NOT_ASSESSED",
                "limitations": [
                    "No EV dataset evidence is available."
                ],
            }

        target_market = str(
            product_profile.get("target_market") or ""
        ).strip()

        available_regions = sorted({
            row["region"] for row in records
        })

        # Select the requested region.
        if target_market:
            matching_regions = [
                region for region in available_regions
                if region.lower() == target_market.lower()
            ]
        else:
            matching_regions = []

        if matching_regions:
            selected_region = matching_regions[0]
        elif "World" in available_regions:
            selected_region = "World"
        else:
            selected_region = available_regions[0]

        selected_records = [
            row for row in records
            if row["region"] == selected_region
        ]

        # Identify vehicle modes mentioned in the product profile.
        profile_text = self._profile_text(product_profile)

        mode_keywords = {
            "Cars": ["car", "cars"],
            "Buses": ["bus", "buses"],
            "Vans": ["van", "vans"],
            "Trucks": ["truck", "trucks"],
        }

        selected_modes = [
            mode for mode, keywords in mode_keywords.items()
            if any(keyword in profile_text for keyword in keywords)
        ]

        if selected_modes:
            selected_records = [
                row for row in selected_records
                if row["mode"] in selected_modes
            ]

        # Filter powertrains only when explicitly indicated.
        powertrain_keywords = {
            "BEV": ["bev", "battery electric"],
            "PHEV": ["phev", "plug-in hybrid"],
            "FCEV": ["fcev", "fuel cell", "hydrogen vehicle"],
        }

        selected_powertrains = [
            powertrain
            for powertrain, keywords in powertrain_keywords.items()
            if any(keyword in profile_text for keyword in keywords)
        ]

        if selected_powertrains:
            selected_records = [
                row for row in selected_records
                if row["powertrain"] in selected_powertrains
            ]

        selected_records.sort(
            key=lambda row: (
                row["year"],
                row["mode"],
                row["powertrain"]
            )
        )

        if not selected_records:
            return {
                **base_analysis,
                "data_status": "NO_MATCHING_EV_RECORDS",
                "assessment": (
                    "No historical EV sales records matched the "
                    "selected region and product characteristics."
                ),
                "market_evidence": {},
                "market_trend": "NOT_ASSESSED",
                "product_demand": "NOT_ASSESSED",
                "competitor_analysis": "NOT_ASSESSED",
                "limitations": [
                    "The dataset does not contain matching records "
                    "for the selected filters."
                ],
            }

        latest_year = max(
            row["year"] for row in selected_records
        )

        latest_year_sales = [
            row for row in selected_records
            if row["year"] == latest_year
        ]

        return {
            **base_analysis,
            "data_status": "EV_HISTORICAL_DATA_AVAILABLE",
            "assessment": (
                "Historical electric vehicle sales evidence was "
                "retrieved from the IEA dataset."
            ),
            "market_evidence": {
                "dataset": "IEA Global Electric Vehicle Sales Dataset",
                "selected_region": selected_region,
                "available_regions": available_regions,
                "coverage": {
                    "start_year": min(
                        row["year"] for row in selected_records
                    ),
                    "end_year": latest_year,
                },
                "unit": "Vehicles",
                "historical_sales": selected_records,
                "latest_year": latest_year,
                "latest_year_sales": latest_year_sales,
            },
            "market_trend": "NOT_ASSESSED",
            "product_demand": "NOT_ASSESSED",
            "competitor_analysis": "NOT_ASSESSED",
            "limitations": [
                "The dataset contains historical EV sales, not "
                "future market predictions.",
                "Historical sales do not directly establish "
                "demand for the submitted product.",
                "Vehicle modes and powertrains are kept separate.",
                "The dataset covers 2010–2023.",
                "Sales figures are source-reported and have not "
                "been independently verified.",
                "Competitor analysis and market revenue are "
                "not available from this dataset.",
            ],
        }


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
        if product_profile.get("domain") == "automotive":
            analysis = self._analyze_automotive_market(
                product_profile,
                {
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
            )
        elif product_profile.get("domain") == "renewable_energy":
            base_analysis = {
                "product_name": product_name,
                "product_category": product_profile.get(
                    "product_category_suggestion", "Not specified"
                ),
                "target_market": product_profile.get(
                    "target_market", "India"
                ),
                "target_customers": product_profile.get(
                    "target_customers", "Not specified"
                ),
            }

            analysis = self._analyze_renewable_market(
                product_profile, base_analysis
            )

        else:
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