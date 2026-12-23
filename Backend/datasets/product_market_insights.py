
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

# --------------------------------------------------
# 1. PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "fat_india_disclosure.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "product_market_insights.json"

# --------------------------------------------------
# 2. SAMPLE PRODUCT PROFILE
# --------------------------------------------------

product = {
    "product_name": "AI Enterprise Automation Platform",
    "description": (
        "An AI-based platform designed to automate "
        "document processing and business workflows."
    ),
    "problem": (
        "Manual business processes can consume time "
        "and increase operational effort."
    ),
    "target_customers": [
        "Large enterprises",
        "Medium enterprises",
        "Small businesses"
    ],
    "capabilities": [
        "Business software",
        "ERP integration",
        "Big data analytics",
        "AI-based decision support",
        "Customer support automation"
    ]
}

# --------------------------------------------------
# 3. DATASET FEATURE MAPPING
# --------------------------------------------------

features = {
    "b8a4": {
        "name": "Specialised Business Software",
        "relevance": "Business workflow software"
    },
    "b8a5": {
        "name": "Enterprise Resource Planning",
        "relevance": "ERP integration"
    },
    "b11a5": {
        "name": "Big Data Analytics",
        "relevance": "Data-driven automation"
    },
    "c7_1b5": {
        "name": "Chatbots",
        "relevance": "Customer support automation"
    },
    "c8_4b4": {
        "name": "AI or Big Data Algorithms",
        "relevance": "AI-based decision support"
    },
    "c7_5b6": {
        "name": "Big Data Analytics or AI in Advertising",
        "relevance": "AI-based analytics"
    }
}

# --------------------------------------------------
# 4. LOAD DATA
# --------------------------------------------------

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

df = pd.read_csv(DATA_PATH)

required_columns = list(features.keys()) + [
    "s1a_rev", "s1b", "s2e"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# --------------------------------------------------
# 5. CLEAN RESPONSES
# --------------------------------------------------

for col in features:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df[col] = df[col].replace({
        1: "Yes",
        2: "No",
        -9: pd.NA,
        -7: pd.NA
    })

# --------------------------------------------------
# 6. CALCULATE ADOPTION
# --------------------------------------------------

def calculate_adoption(data, column):
    valid = data[column].dropna()

    valid_count = len(valid)
    yes_count = int((valid == "Yes").sum())
    no_count = int((valid == "No").sum())

    rate = (
        round((yes_count / valid_count) * 100, 2)
        if valid_count > 0 else None
    )

    return {
        "valid_responses": valid_count,
        "missing_responses": int(data[column].isna().sum()),
        "yes_count": yes_count,
        "no_count": no_count,
        "adoption_rate_percent": rate
    }

# --------------------------------------------------
# 7. OVERALL ANALYSIS
# --------------------------------------------------

overall = {}

for col, details in features.items():
    overall[col] = {
        "feature_name": details["name"],
        "product_relevance": details["relevance"],
        **calculate_adoption(df, col)
    }

# --------------------------------------------------
# 8. GROUP-WISE ANALYSIS
# --------------------------------------------------

def group_analysis(data, group_column):
    results = {}

    for group_name, group_data in data.groupby(
        group_column, dropna=False
    ):
        group_name = str(group_name)

        results[group_name] = {}

        for col, details in features.items():
            results[group_name][col] = {
                "feature_name": details["name"],
                **calculate_adoption(group_data, col)
            }

    return results


sector_analysis = group_analysis(df, "s1a_rev")
firm_size_analysis = group_analysis(df, "s1b")
state_analysis = group_analysis(df, "s2e")

# --------------------------------------------------
# 9. DATA QUALITY NOTES
# --------------------------------------------------

data_quality = {
    "total_observations": len(df),
    "survey_period": "2021-2023",
    "dataset": "World Bank Firm Adoption of Technology Survey",
    "notes": [
        "Adoption rates use valid responses only.",
        "Missing responses are not treated as No.",
        "A null adoption rate means no valid responses.",
        "Survey observations are not direct market-size estimates.",
        "The current dataset contains Tamil Nadu and Uttar Pradesh observations."
    ]
}

# --------------------------------------------------
# 10. GENERATE FINAL REPORT
# --------------------------------------------------

report = {
    "report_type": "Product-Specific Market Insights",
    "generated_at": datetime.now().isoformat(),
    "data_status": "PUBLIC_REAL",
    "product_profile": product,
    "data_quality": data_quality,
    "overall_adoption": overall,
    "sector_wise_analysis": sector_analysis,
    "firm_size_analysis": firm_size_analysis,
    "state_wise_analysis": state_analysis
}

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

print("\nPRODUCT MARKET INSIGHT GENERATION COMPLETED")
print("------------------------------------------")
print("Product:", product["product_name"])
print("Total observations:", len(df))
print("Features analysed:", len(features))
print("Output saved:", OUTPUT_PATH)

print("\nOVERALL ADOPTION SUMMARY")

for col, result in overall.items():
    rate = result["adoption_rate_percent"]

    print(
        result["feature_name"],
        ":", f"{rate}%" if rate is not None else "N/A"
    )
