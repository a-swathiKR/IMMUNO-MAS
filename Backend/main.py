from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from pathlib import Path
import json

from agents.agent_manager import AgentManager
from agents.product_understanding import understand_product
from agents.portfolio_manager import PortfolioManager
from datetime import datetime, timezone
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="IMMUNO-MAS",
    description=(
        "Multi-Agent System with Behavioral Fingerprinting, "
        "Anomaly Detection, and Cyber Resilience (Absorb → Adapt → Recover)."
    ),
    version="2.0.0",
)

# Allow the local Vite development server to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

manager = AgentManager(
    warn_threshold=2,
    recovery_cooldown_s=60.0,
)
portfolio_manager = manager.portfolio_manager
portfolio_manager.resilience_engine = manager.resilience_engine
PRODUCTS_FILE = BASE_DIR / "data" / "product_proposals.json"


def read_json_file(path: Path, fallback):
    """Read a project data file safely and return fallback on missing/invalid data."""
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return fallback




class ProductUnderstandingRequest(BaseModel):
    company_name: Optional[str] = None
    product_name: str
    description: str
    problem_statement: Optional[str] = None
    key_features: list[str] = Field(default_factory=list)
    target_customers: Optional[str] = None
    target_market: Optional[str] = None

    @classmethod
    def validate_input(cls, values):
        return values


@app.post("/products/understand", tags=["Corporate Analysis"])
def product_understanding(body: ProductUnderstandingRequest):
    """Create a preliminary product profile for user review.

    This endpoint does not run market research and does not yet invoke MA-01/RA-01.
    """
    if not body.product_name.strip():
        raise HTTPException(status_code=422, detail="product_name must not be empty")
    if len(body.description.strip()) < 20:
        raise HTTPException(
            status_code=422,
            detail="Please provide a product description of at least 20 characters.",
        )
    payload = body.model_dump()
    return understand_product(payload)


class ProductConfirmationRequest(BaseModel):
    company_name: Optional[str] = None
    product_profile: dict
    market_research_directions: list[str] = Field(default_factory=list)
    risk_assessment_directions: list[str] = Field(default_factory=list)
    extraction: dict = Field(default_factory=dict)


@app.post("/products/confirm", tags=["Corporate Analysis"])
def confirm_product(body: ProductConfirmationRequest):
    """Persist a user-confirmed profile and run preliminary MA/RA analysis."""
    profile = body.product_profile
    product_name = str(profile.get("product_name", "")).strip()
    if not product_name:
        raise HTTPException(status_code=422, detail="Confirmed profile must include product_name.")
    if not str(profile.get("purpose_summary", "")).strip():
        raise HTTPException(status_code=422, detail="Confirmed profile must include purpose_summary.")

    record = {
        "proposal_id": str(uuid4()),
        "company_name": body.company_name,
        "product_profile": profile,
        "market_research_directions": body.market_research_directions,
        "risk_assessment_directions": body.risk_assessment_directions,
        "extraction": body.extraction,
        "status": "CONFIRMED",
        "data_classification": "SAMPLE_OR_USER_PROVIDED_PROPOSAL",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    PRODUCTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    records = read_json_file(PRODUCTS_FILE, [])
    if not isinstance(records, list):
        records = []
    records.append(record)
    temp_file = PRODUCTS_FILE.with_suffix(".tmp")
    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=2, ensure_ascii=False)
    temp_file.replace(PRODUCTS_FILE)

    analysis_profile = {
        **profile,
        "market_research_directions": body.market_research_directions,
        "risk_assessment_directions": body.risk_assessment_directions,
    }
    report = portfolio_manager.analyze_product_proposal(analysis_profile)
    return {"message": "Product profile saved and preliminary agent analysis completed.", "proposal": record, "report": report}


@app.get("/products", tags=["Corporate Analysis"])
def list_product_proposals():
    records = read_json_file(PRODUCTS_FILE, [])
    return {"proposals": records if isinstance(records, list) else []}


# ---------------------------------------------------------------------------
# Core and diagnostic endpoints
# ---------------------------------------------------------------------------

@app.get("/", tags=["Core"])
def home():
    return {"message": "AI-DNA SHIELD is running"}


@app.get("/health", tags=["Health"])
def health_check():
    """Lightweight liveness check: confirms the FastAPI process responds."""
    return {
        "status": "healthy",
        "message": "IMMUNO-MAS backend is running",
        "version": app.version,
    }


@app.get("/health/detailed", tags=["Health"])
def detailed_health_check():
    """Check registered API routes and report endpoint availability, not business correctness."""
    required_paths = [
        "/health", "/agents", "/behavior/logs", "/behavior/anomalies",
        "/behavior/fingerprints", "/resilience/status", "/resilience/events",
        "/settings", "/run", "/resilience/simulate",
    ]
    registered = {route.path for route in app.routes}
    checks = {
        path: ("PASS" if path in registered else "FAIL")
        for path in required_paths
    }
    failed = [path for path, status in checks.items() if status == "FAIL"]
    return {
        "overall_status": "healthy" if not failed else "degraded",
        "server": "healthy",
        "checks": checks,
        "summary": {
            "total": len(checks),
            "passed": len(checks) - len(failed),
            "failed": len(failed),
        },
        "note": "Route registration is checked here; endpoint behavior requires functional tests.",
    }


@app.get("/agents", tags=["Agents"])
def list_agents():
    """Return primary and backup agent records in the format expected by the UI."""
    status_data = manager.get_system_status()
    health_map = status_data.get("agent_health", {})
    active_backups = set(status_data.get("active_backups", {}).values())
    definitions = [
        ("PM-01", "Portfolio Manager", "Portfolio decision coordinator", False),
        ("MA-01", "Market Analyst", "Market analysis", False),
        ("RA-01", "Risk Analyst", "Risk analysis", False),
        ("MA-02", "Backup Market Analyst", "Standby market analysis", True),
        ("RA-02", "Backup Risk Analyst", "Standby risk analysis", True),
    ]
    records = []
    for agent_id, name, role, is_backup in definitions:
        record = health_map.get(agent_id, {})
        status = record.get("status", "STANDBY" if is_backup else "HEALTHY")
        active_backup = agent_id in active_backups
        if is_backup and not active_backup and status == "HEALTHY":
            status = "STANDBY"
        records.append({
            "id": agent_id,
            "agent_id": agent_id,
            "name": name,
            "role": role,
            "designation": "BACKUP" if is_backup else "PRIMARY",
            "status": status,
            "raw_status": status,
            "warn_count": record.get("warn_count", 0),
            "total_warnings": record.get("total_warnings", record.get("warn_count", 0)),
            "total_quarantines": record.get("total_quarantines", 0),
            "is_active_backup": active_backup,
            "available": status in {"HEALTHY", "ACTIVE", "ONLINE", "STANDBY"},
        })
    return {"agents": records}


@app.get("/behavior/logs", tags=["Behavior"])
def behavior_logs():
    logs = read_json_file(BASE_DIR / "data" / "behavior_logs.json", [])
    return {"logs": logs if isinstance(logs, list) else []}


@app.get("/behavior/anomalies", tags=["Behavior"])
def behavior_anomalies():
    logs = read_json_file(BASE_DIR / "data" / "behavior_logs.json", [])
    if not isinstance(logs, list):
        logs = []
    anomalies = []
    previous = None
    for event in logs:
        if not isinstance(event, dict):
            continue
        try:
            anomalies.extend(manager.anomaly_detector.detect_event_anomaly(event, previous))
        except (KeyError, TypeError, ValueError):
            # Skip malformed individual records without failing the whole endpoint.
            pass
        previous = event
    return {"anomalies": anomalies}


@app.get("/behavior/fingerprints", tags=["Behavior"])
def behavior_fingerprints():
    fingerprints = read_json_file(
        BASE_DIR / "fingerprint" / "behavioral_fingerprints.json", {}
    )
    return {"fingerprints": fingerprints}


@app.get("/settings", tags=["Settings"])
def get_settings():
    return {
        "application": app.title,
        "version": app.version,
        "api_base": "http://127.0.0.1:8000",
        "resilience": {
            "warning_threshold": 2,
            "recovery_cooldown_seconds": 60,
        },
        "primary_agents": ["PM-01", "MA-01", "RA-01"],
        "backup_agents": ["MA-02", "RA-02"],
    }


@app.get("/run", tags=["Core"])
def run_multi_agent_system():
    """Execute one full decision cycle with anomaly detection and resilience triage."""
    return manager.run_system()


@app.get("/baseline", tags=["Core"])
def collect_baseline(iterations: int = 20):
    if iterations < 1 or iterations > 500:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 500")
    return manager.collect_baseline(iterations)


# ---------------------------------------------------------------------------
# Cyber-resilience endpoints
# ---------------------------------------------------------------------------

@app.get("/resilience/status", tags=["Cyber Resilience"])
def resilience_status():
    return manager.get_system_status()


@app.get("/resilience/events", tags=["Cyber Resilience"])
def resilience_events():
    status = manager.get_system_status()
    return {"events": status.get("recent_resilience_events", [])}


@app.post("/resilience/recover/{agent_id}", tags=["Cyber Resilience"])
def manual_recover(agent_id: str):
    valid_agents = {"PM-01", "MA-01", "RA-01"}
    if agent_id not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown agent '{agent_id}'. Valid agents: {sorted(valid_agents)}",
        )
    return manager.recover_agent(agent_id)


class SimulateRequest(BaseModel):
    anomaly_type: Optional[str] = "PRIVILEGE_ESCALATION"
    agent_id: Optional[str] = "MA-01"
    description: Optional[str] = None


@app.post("/resilience/simulate", tags=["Cyber Resilience"])
def simulate_anomaly(body: SimulateRequest):
    valid_types = {
        "PRIVILEGE_ESCALATION", "UNKNOWN_ACTION", "UNAUTHORIZED_TARGET",
        "SEQUENCE_VIOLATION", "RUN_STRUCTURE_ANOMALY", "TIMING_ANOMALY",
    }
    if body.anomaly_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown anomaly_type '{body.anomaly_type}'. Valid types: {sorted(valid_types)}",
        )
    valid_agents = {"PM-01", "MA-01", "RA-01"}
    if body.agent_id not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown agent '{body.agent_id}'. Valid agents: {sorted(valid_agents)}",
        )
    return manager.simulate_anomaly(
        anomaly_type=body.anomaly_type,
        agent_id=body.agent_id,
        description=body.description,
    )
