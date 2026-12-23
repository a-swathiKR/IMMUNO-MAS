"""Product understanding for corporate product-deployment proposals.

This first prototype uses transparent keyword/rule-based extraction. It does
not call an LLM and must be treated as a draft for user review.
"""

from typing import Any

CATEGORY_RULES = {
    "Enterprise AI Software": ["enterprise", "artificial intelligence", " ai ", "machine learning", "generative ai", "llm", "copilot"],
    "Workflow Automation": ["workflow", "automation", "automate", "process automation", "rpa"],
    "Cybersecurity Software": ["cybersecurity", "security", "threat detection", "fraud detection", "zero trust"],
    "Financial Technology": ["fintech", "payment", "banking", "financial", "lending"],
    "Healthcare Technology": ["healthcare", "hospital", "clinical", "medical", "patient"],
    "Education Technology": ["education", "learning", "student", "classroom", "training platform"],
    "Data Analytics Software": ["analytics", "business intelligence", "dashboard", "data analysis", "forecasting"],
}

MARKET_RULES = {
    "Enterprise AI and software": ["enterprise", "artificial intelligence", " ai ", "machine learning", "generative ai", "llm"],
    "Business process automation": ["workflow", "automation", "automate", "process"],
    "Cybersecurity": ["cybersecurity", "security", "threat", "fraud"],
    "Financial services technology": ["bank", "banking", "payment", "financial", "fintech"],
    "Healthcare technology": ["healthcare", "hospital", "clinical", "medical", "patient"],
    "Education technology": ["education", "learning", "student", "classroom"],
    "Data and analytics": ["analytics", "business intelligence", "data", "forecast", "dashboard"],
}

RISK_RULES = {
    "Data privacy and security": ["data", "customer information", "personal information", "privacy", "cloud"],
    "AI model reliability and bias": ["artificial intelligence", " ai ", "machine learning", "generative ai", "llm", "automated decision"],
    "Integration and deployment complexity": ["integration", "enterprise", "legacy", "workflow", "deployment"],
    "Customer adoption and change management": ["employee", "customer", "user", "adoption", "training"],
    "Regulatory and compliance requirements": ["bank", "banking", "healthcare", "medical", "financial", "personal information"],
}


def _matched_labels(text: str, rules: dict[str, list[str]]) -> list[str]:
    normalized = f" {text.lower()} "
    return [label for label, terms in rules.items() if any(term in normalized for term in terms)]


def understand_product(payload: dict[str, Any]) -> dict[str, Any]:
    name = payload["product_name"].strip()
    description = payload["description"].strip()
    problem = (payload.get("problem_statement") or "").strip()
    features = payload.get("key_features") or []
    customers = payload.get("target_customers") or ""
    geography = payload.get("target_market") or ""
    combined = " ".join([name, description, problem, " ".join(features), customers, geography])

    categories = _matched_labels(combined, CATEGORY_RULES)
    markets = _matched_labels(combined, MARKET_RULES)
    risks = _matched_labels(combined, RISK_RULES)

    category = categories[0] if categories else "Needs manual classification"
    if not markets:
        markets = ["Market segment requires confirmation"]
    if not risks:
        risks = ["General product, financial and operational risks require assessment"]

    # Confidence is deliberately conservative and describes rule coverage, not factual certainty.
    evidence_fields = sum(bool(x) for x in [description, problem, features, customers, geography])
    confidence = round(min(0.85, 0.35 + evidence_fields * 0.10 + (0.10 if categories else 0)), 2)

    return {
        "product_profile": {
            "product_name": name,
            "product_category_suggestion": category,
            "purpose_summary": description,
            "problem_to_solve": problem or "Not provided – company input required",
            "key_features": features,
            "target_customers": customers or "Not provided – company input required",
            "target_market": geography or "Not provided – company input required",
        },
        "market_research_directions": markets,
        "risk_assessment_directions": risks,
        "extraction": {
            "method": "transparent_keyword_rules_v1",
            "confidence": confidence,
            "requires_user_confirmation": True,
            "notice": "This is a preliminary rule-based profile, not verified market research or an LLM-generated conclusion. Review and correct it before sending it to MA-01 and RA-01.",
        },
    }
