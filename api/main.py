"""
ArthaIQ API Server

FastAPI application that exposes the complete decision pipeline
as REST endpoints for frontend integration.
"""

import os
import sys
import logging
import csv
import json
import math
import hashlib
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime

import numpy as np
from fastapi import FastAPI, HTTPException, UploadFile, File, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/.."))

from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline, ACTION_COSTS

# =====================================================================
# Logging Configuration
# =====================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =====================================================================
# Pydantic Models for Request/Response Validation
# =====================================================================

class AILayerOutput(BaseModel):
    """AI Layer prediction output"""
    risk_score: float = Field(..., ge=0, le=1)
    risk_category: str = Field(..., description="Low Risk, Medium Risk, or High Risk")
    payment_probability: float = Field(..., ge=0, le=1)
    expected_delay_days: float = Field(..., ge=0)


class QuantumLayerOutput(BaseModel):
    """Quantum Behavioral Encoding Layer output"""
    basis_probs: Optional[Dict[str, float]] = None
    psi: List[float] = Field(..., description="[Willing, Constrained, Avoidant] probabilities")
    dominant_state: str = Field(..., description="WILLING, CONSTRAINED, or AVOIDANT")


class CostMetrics(BaseModel):
    """Cost and efficiency metrics"""
    action_cost: float = Field(..., ge=0)
    expected_recovery: float = Field(..., ge=0)
    net_value: float
    roi: float
    cost_efficiency_score: float
    action_effectiveness: float = Field(..., ge=0, le=1)


class OptimizationMetrics(BaseModel):
    """Baseline comparison metrics"""
    baseline_action: str
    baseline_cost: float
    baseline_expected_recovery: float
    cost_savings: float
    cost_reduction_pct: float
    recovery_improvement: float
    recovery_improvement_pct: float


class RecoveryProjection(BaseModel):
    """Recovery projection metrics"""
    expected_amount: float
    outstanding_balance: float
    recovery_rate: float
    expected_recovery_days: float


class CustomerInput(BaseModel):
    """Customer data input"""
    customer_id: str = Field(..., description="Unique customer identifier")
    
    # Financial metrics
    emi_amount: float = Field(..., ge=0, description="Monthly EMI amount (₹)")
    outstanding_balance: float = Field(..., ge=0, description="Outstanding loan balance (₹)")
    
    # Payment behavior
    current_dpd: int = Field(0, ge=0, description="Days past due")
    missed_emi_6m: int = Field(0, ge=0, description="Missed EMIs in 6 months")
    on_time_payment_ratio_12m: float = Field(1.0, ge=0, le=1, description="On-time payment ratio")
    dpd_trend_slope_30d: float = Field(0, description="DPD trend slope last 30 days")
    response_rate: float = Field(0.5, ge=0, le=1, description="Response rate to communications")
    broken_ptp_count_90d: int = Field(0, ge=0, description="Broken promises to pay in 90 days")
    
    # Additional optional fields
    snapshot_date: Optional[str] = Field(None, description="Date of data snapshot (YYYY-MM-DD)")
    origination_date: Optional[str] = Field(None, description="Loan origination date (YYYY-MM-DD)")
    phone_number: Optional[str] = None
    risk_bucket: Optional[str] = None


class DecisionResponse(BaseModel):
    """Complete decision pipeline response"""
    customer_id: str
    timestamp: str
    ai_layer: AILayerOutput
    quantum_layer: QuantumLayerOutput
    quantum_stress: float = Field(..., ge=0, le=1)
    final_risk_band: str = Field(..., description="LOW, MEDIUM, or HIGH")
    recommended_action: str = Field(..., description="Recommended collection action")
    cost_metrics: CostMetrics
    optimization: OptimizationMetrics
    recovery_projection: RecoveryProjection


class IntegratedLayerOutput(BaseModel):
    """Integrated decision output"""
    final_risk_band: str = Field(..., description="LOW, MEDIUM, or HIGH")
    recommended_action: str = Field(..., description="Recommended collection action")
    quantum_stress: float = Field(..., ge=0, le=1)
    expected_recovery_amount: float = Field(..., ge=0)
    expected_recovery_days: float = Field(..., ge=0)


class PortfolioCustomerResponse(BaseModel):
    """Portfolio customer with AI/Quantum/Integrated outputs"""
    customer_id: str
    account_id: Optional[str] = None
    customer_name: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    mobile_number: Optional[str] = None
    snapshot_date: Optional[str] = None
    origination_date: Optional[str] = None
    current_dpd: Optional[int] = None
    risk_bucket: Optional[str] = None
    outstanding_balance: Optional[float] = None
    payment_probability: Optional[float] = None
    risk_category: Optional[str] = None
    ai_layer: AILayerOutput
    quantum_layer: QuantumLayerOutput
    integrated_layer: IntegratedLayerOutput


class PortfolioResponse(BaseModel):
    """Portfolio customer list response"""
    total_customers: int
    customers: List[PortfolioCustomerResponse]


class TaskQueueCustomer(BaseModel):
    customer_id: str
    account_id: Optional[str] = None
    current_dpd: Optional[int] = None
    risk_score: float
    payment_probability: float
    recommended_action: str
    risk_bucket: Optional[str] = None
    priority: str


class ActionScenario(BaseModel):
    action: str
    expected_recovery: float
    action_cost: float
    roi: float
    recovery_rate: float
    expected_recovery_days: float
    action_effectiveness: float


class PortfolioCustomerDetailResponse(BaseModel):
    customer_id: str
    account_id: Optional[str] = None
    customer_name: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    mobile_number: Optional[str] = None
    current_dpd: Optional[int] = None
    outstanding_balance: Optional[float] = None
    ai_layer: AILayerOutput
    quantum_layer: QuantumLayerOutput
    recommended_action: str
    recommended_contact: Optional[str] = None
    other_actions: List[ActionScenario]


class AddCustomerInput(BaseModel):
    customer_id: str
    account_id: Optional[str] = None
    mobile_number: Optional[str] = None
    snapshot_date: Optional[str] = None
    origination_date: Optional[str] = None
    loan_type: Optional[str] = None
    origination_channel: Optional[str] = None
    secured_flag: Optional[int] = 0
    loan_amount_original: Optional[float] = 0.0
    outstanding_balance: Optional[float] = 0.0
    emi_amount: Optional[float] = 0.0
    interest_rate_annual: Optional[float] = 0.0
    tenure_months: Optional[int] = 0
    tenure_remaining_months: Optional[int] = 0
    credit_score: Optional[int] = 0
    current_dpd: Optional[int] = 0
    missed_emi_6m: Optional[int] = 0
    on_time_payment_ratio_12m: Optional[float] = 0.0
    dpd_trend_slope_30d: Optional[float] = 0.0
    response_rate: Optional[float] = 0.0
    broken_ptp_count_90d: Optional[int] = 0
    risk_bucket: Optional[str] = None
    prob_payment_30d_proxy: Optional[float] = 0.0

    class Config:
        extra = "allow"


class OutcomeInput(BaseModel):
    customer_id: str
    account_id: Optional[str] = None
    outcome: str
    notes: Optional[str] = None

class BatchDecisionResponse(BaseModel):
    """Response for batch processing"""
    total_customers: int
    successful: int
    failed: int
    decisions: List[DecisionResponse]
    summary: Dict[str, Any]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    models_loaded: bool
    timestamp: str


class AuthRegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str


class AuthLoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class UserProfile(BaseModel):
    name: str
    email: str
    role: str


# =====================================================================
# FastAPI Application Setup
# =====================================================================
app = FastAPI(
    title="ArthaIQ Decision Pipeline API",
    description="Quantum-enhanced portfolio decision system API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure as needed for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================================
# Global State - Models
# =====================================================================
_pipeline: Optional[ArthaIQDecisionPipeline] = None
_ai_layer: Optional[ArthaIAILayer] = None
_portfolio_cache: Optional[List[PortfolioCustomerResponse]] = None
_portfolio_row_map: Optional[Dict[str, Dict[str, Any]]] = None
_portfolio_result_map: Optional[Dict[str, Dict[str, Any]]] = None
_identity_map: Optional[Dict[str, Dict[str, Any]]] = None
_users: Dict[str, Dict[str, Any]] = {}
_tokens: Dict[str, str] = {}
_users_path = os.path.join("data", "processed", "auth_users.json")


def _load_identity_map() -> Dict[str, Dict[str, Any]]:
    global _identity_map
    if _identity_map is not None:
        return _identity_map

    identity_path = "/Users/preetika/Downloads/customer_identity_mapping.csv"
    if not os.path.exists(identity_path):
        logger.warning("Identity mapping file not found: %s", identity_path)
        _identity_map = {}
        return _identity_map

    mapping: Dict[str, Dict[str, Any]] = {}
    with open(identity_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cid = row.get("customer_id")
            if cid:
                mapping[cid] = row
    _identity_map = mapping
    return _identity_map


def _get_portfolio_dataset_path() -> str:
    preferred_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    fallback_path = "/Users/preetika/Downloads/arthaIQ_ai_layer_synth.csv"
    dataset_path = preferred_path if os.path.exists(preferred_path) else fallback_path
    if not os.path.exists(dataset_path):
        raise HTTPException(status_code=404, detail=f"Dataset not found at {dataset_path}")
    return dataset_path


def _find_customer_row(customer_id: str) -> Optional[Dict[str, Any]]:
    try:
        dataset_path = _get_portfolio_dataset_path()
    except HTTPException:
        return None

    with open(dataset_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("customer_id") == customer_id:
                return row
    return None


def _parse_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except Exception:
        return default


def _parse_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == "":
            return default
        return int(float(value))
    except Exception:
        return default


def _clamp01(value: Any) -> float:
    try:
        val = float(value)
    except Exception:
        return 0.0
    if val < 0:
        return 0.0
    if val > 1:
        return 1.0
    return val


def _build_customer_input(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "customer_id": row.get("customer_id") or row.get("account_id") or "UNKNOWN",
        "emi_amount": _parse_float(row.get("emi_amount")),
        "outstanding_balance": _parse_float(row.get("outstanding_balance")),
        "current_dpd": _parse_int(row.get("current_dpd")),
        "missed_emi_6m": _parse_int(row.get("missed_emi_6m")),
        "on_time_payment_ratio_12m": _parse_float(row.get("on_time_payment_ratio_12m")),
        "dpd_trend_slope_30d": _parse_float(row.get("dpd_trend_slope_30d")),
        "response_rate": _parse_float(row.get("response_rate"), default=0.5),
        "broken_ptp_count_90d": _parse_int(row.get("broken_ptp_count_90d")),
        "snapshot_date": row.get("snapshot_date"),
        "origination_date": row.get("origination_date"),
        "phone_number": row.get("Mobile Number") or row.get("mobile_number"),
        "risk_bucket": row.get("risk_bucket"),
    }


def _load_portfolio_cache(force_refresh: bool = False) -> List[PortfolioCustomerResponse]:
    global _portfolio_cache, _portfolio_row_map, _portfolio_result_map
    if _portfolio_cache is not None and not force_refresh:
        return _portfolio_cache

    if _pipeline is None:
        raise HTTPException(status_code=503, detail="Models not loaded.")

    preferred_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    fallback_path = "/Users/preetika/Downloads/arthaIQ_ai_layer_synth.csv"
    dataset_path = preferred_path if os.path.exists(preferred_path) else fallback_path
    if not os.path.exists(dataset_path):
        raise HTTPException(status_code=404, detail=f"Dataset not found at {dataset_path}")

    identity_map = _load_identity_map()
    customers: List[PortfolioCustomerResponse] = []
    row_map: Dict[str, Dict[str, Any]] = {}
    result_map: Dict[str, Dict[str, Any]] = {}
    with open(dataset_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            customer_input = _build_customer_input(row)
            result = _pipeline.run(customer_input)
            customer_id = customer_input["customer_id"]
            identity = identity_map.get(customer_id, {})

            risk_bucket = row.get("risk_bucket")
            risk_category = f"{risk_bucket} Risk" if risk_bucket else result["ai_layer"]["risk_category"]
            payment_probability = _parse_float(row.get("prob_payment_30d_proxy"))

            ai_layer = dict(result["ai_layer"])
            ai_layer["risk_score"] = _clamp01(ai_layer.get("risk_score"))
            ai_layer["payment_probability"] = _clamp01(ai_layer.get("payment_probability"))
            ai_layer["expected_delay_days"] = max(float(ai_layer.get("expected_delay_days", 0.0)), 0.0)

            integrated = IntegratedLayerOutput(
                final_risk_band=result["final_risk_band"],
                recommended_action=result["recommended_action"],
                quantum_stress=result["quantum_stress"],
                expected_recovery_amount=result["recovery_projection"]["expected_amount"],
                expected_recovery_days=result["recovery_projection"]["expected_recovery_days"],
            )

            customers.append(
                PortfolioCustomerResponse(
                    customer_id=customer_id,
                    account_id=row.get("account_id"),
                    customer_name=identity.get("customer_name"),
                    email=identity.get("email_address"),
                    address=identity.get("home_address"),
                    mobile_number=row.get("Mobile Number") or row.get("mobile_number"),
                    snapshot_date=row.get("snapshot_date"),
                    origination_date=row.get("origination_date"),
                    current_dpd=customer_input.get("current_dpd"),
                    risk_bucket=risk_bucket,
                    outstanding_balance=_parse_float(row.get("outstanding_balance")),
                    payment_probability=payment_probability,
                    risk_category=risk_category,
                    ai_layer=AILayerOutput(**ai_layer),
                    quantum_layer=QuantumLayerOutput(
                        basis_probs=result["quantum_layer"].get("basis_probs"),
                        psi=result["quantum_layer"]["psi"],
                        dominant_state=result["quantum_layer"]["dominant_state"],
                    ),
                    integrated_layer=integrated,
                )
            )
            row_map[customer_id] = row
            result_map[customer_id] = {
                "customer_input": customer_input,
                "ai_layer": ai_layer,
                "quantum_layer": result["quantum_layer"],
                "recommended_action": result["recommended_action"],
                "quantum_stress": result["quantum_stress"],
                "recovery_projection": result["recovery_projection"],
            }

    _portfolio_cache = customers
    _portfolio_row_map = row_map
    _portfolio_result_map = result_map
    return customers


def initialize_models() -> bool:
    """Initialize AI and quantum models"""
    global _pipeline, _ai_layer
    
    try:
        logger.info("Initializing models...")
        
        # Load AI Layer
        _ai_layer = ArthaIAILayer()
        ai_model_path = "artha_ai_artifacts.pkl"
        
        if os.path.exists(ai_model_path):
            _ai_layer.load_model(ai_model_path)
            logger.info("✅ AI Layer loaded successfully")
        else:
            logger.warning(f"⚠️  AI model not found at {ai_model_path}")
            return False
        
        # Load QBEL parameters
        qbel_params_path = "data/processed/qbel_params.npy"
        if os.path.exists(qbel_params_path):
            qbel_params = np.load(qbel_params_path)
            logger.info("✅ QBEL parameters loaded successfully")
        else:
            logger.warning(f"⚠️  QBEL parameters not found at {qbel_params_path}")
            return False
        
        # Initialize pipeline
        _pipeline = ArthaIQDecisionPipeline(
            ai_layer=_ai_layer,
            qbel_params=qbel_params,
            qbel_meta_path="data/processed/qbel_meta.json"
        )
        logger.info("✅ Decision pipeline initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error initializing models: {str(e)}")
        return False


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _load_users_from_disk() -> None:
    global _users
    if not os.path.exists(_users_path):
        _users = {}
        return

    try:
        with open(_users_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                _users = data
            else:
                _users = {}
    except Exception as exc:
        logger.warning("Failed to load users file: %s", exc)
        _users = {}


def _save_users_to_disk() -> None:
    os.makedirs(os.path.dirname(_users_path), exist_ok=True)
    with open(_users_path, "w", encoding="utf-8") as f:
        json.dump(_users, f, indent=2, sort_keys=True)


# =====================================================================
# API Endpoints
# =====================================================================

@app.on_event("startup")
async def startup_event():
    """Load models on startup"""
    logger.info("🚀 Starting ArthaIQ API Server...")
    _load_users_from_disk()
    success = initialize_models()
    if not success:
        logger.error("⚠️  Failed to initialize models. Some endpoints may not work.")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if _pipeline is not None else "degraded",
        models_loaded=_pipeline is not None,
        timestamp=datetime.now().isoformat()
    )


@app.post("/api/v1/auth/register", response_model=AuthResponse)
async def register_user(payload: AuthRegisterRequest):
    email = payload.email.strip().lower()
    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email address.")

    role = payload.role.strip().lower()
    if role not in {"agent", "manager", "admin"}:
        raise HTTPException(status_code=400, detail="Invalid role.")

    if email in _users:
        raise HTTPException(status_code=400, detail="User already exists.")

    user = {
        "name": payload.name.strip() or "User",
        "email": email,
        "role": role,
        "password_hash": _hash_password(payload.password),
        "created_at": datetime.now().isoformat(),
    }
    _users[email] = user
    _save_users_to_disk()
    token = str(uuid.uuid4())
    _tokens[token] = email

    return AuthResponse(
        access_token=token,
        user={
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
        },
    )


@app.post("/api/v1/auth/login", response_model=AuthResponse)
async def login_user(payload: AuthLoginRequest):
    email = payload.email.strip().lower()
    user = _users.get(email)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    if user["password_hash"] != _hash_password(payload.password):
        raise HTTPException(status_code=401, detail="Invalid credentials.")
    token = str(uuid.uuid4())
    _tokens[token] = email

    return AuthResponse(
        access_token=token,
        user={
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
        },
    )


@app.get("/api/v1/auth/me", response_model=UserProfile)
async def get_current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token.")

    token = authorization.split(" ", 1)[1].strip()
    email = _tokens.get(token)
    if not email or email not in _users:
        raise HTTPException(status_code=401, detail="Invalid token.")

    user = _users[email]
    return UserProfile(
        name=user["name"],
        email=user["email"],
        role=user["role"],
    )


@app.post("/api/v1/decision", response_model=DecisionResponse)
async def get_decision(customer: CustomerInput):
    """
    Get decision recommendation for a single customer
    
    Returns AI predictions, quantum behavioral state, and recommended action
    with cost/efficiency metrics.
    """
    if _pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Models not loaded. Please retrain and restart the server."
        )
    
    try:
        # Convert Pydantic model to dict
        customer_dict = customer.dict()
        
        logger.info(f"Processing decision for customer {customer.customer_id}")
        
        # Run full pipeline
        result = _pipeline.run(customer_dict)
        
        # Format response
        response = DecisionResponse(
            customer_id=customer.customer_id,
            timestamp=datetime.now().isoformat(),
            ai_layer=AILayerOutput(**result["ai_layer"]),
            quantum_layer=QuantumLayerOutput(
                basis_probs=result["quantum_layer"].get("basis_probs"),
                psi=result["quantum_layer"]["psi"],
                dominant_state=result["quantum_layer"]["dominant_state"]
            ),
            quantum_stress=result["quantum_stress"],
            final_risk_band=result["final_risk_band"],
            recommended_action=result["recommended_action"],
            cost_metrics=CostMetrics(**result["cost_metrics"]),
            optimization=OptimizationMetrics(**result["optimization"]),
            recovery_projection=RecoveryProjection(**result["recovery_projection"])
        )
        
        logger.info(f"✅ Decision processed for {customer.customer_id}: {response.recommended_action}")
        return response
        
    except Exception as e:
        logger.error(f"❌ Error processing decision: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Error processing customer data: {str(e)}"
        )


@app.post("/api/v1/batch-decision", response_model=BatchDecisionResponse)
async def batch_decisions(customers: List[CustomerInput]):
    """
    Process decisions for multiple customers
    
    Returns decisions and summary metrics for batch processing.
    """
    if _pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Models not loaded."
        )
    
    decisions = []
    failed_customers = []
    
    logger.info(f"Processing batch of {len(customers)} customers")
    
    for customer in customers:
        try:
            customer_dict = customer.dict()
            result = _pipeline.run(customer_dict)
            
            decision = DecisionResponse(
                customer_id=customer.customer_id,
                timestamp=datetime.now().isoformat(),
                ai_layer=AILayerOutput(**result["ai_layer"]),
                quantum_layer=QuantumLayerOutput(
                    basis_probs=result["quantum_layer"].get("basis_probs"),
                    psi=result["quantum_layer"]["psi"],
                    dominant_state=result["quantum_layer"]["dominant_state"]
                ),
                quantum_stress=result["quantum_stress"],
                final_risk_band=result["final_risk_band"],
                recommended_action=result["recommended_action"],
                cost_metrics=CostMetrics(**result["cost_metrics"]),
                optimization=OptimizationMetrics(**result["optimization"]),
                recovery_projection=RecoveryProjection(**result["recovery_projection"])
            )
            decisions.append(decision)
            
        except Exception as e:
            logger.error(f"Error processing {customer.customer_id}: {str(e)}")
            failed_customers.append({
                "customer_id": customer.customer_id,
                "error": str(e)
            })
    
    # Calculate summary metrics
    if decisions:
        actions = [d.recommended_action for d in decisions]
        total_cost_savings = sum(d.optimization.cost_savings for d in decisions)
        total_recovery = sum(d.recovery_projection.expected_amount for d in decisions)
        avg_quantum_stress = np.mean([d.quantum_stress for d in decisions])
        
        action_distribution = {
            action: actions.count(action) for action in set(actions)
        }
    else:
        action_distribution = {}
        total_cost_savings = 0
        total_recovery = 0
        avg_quantum_stress = 0
    
    return BatchDecisionResponse(
        total_customers=len(customers),
        successful=len(decisions),
        failed=len(failed_customers),
        decisions=decisions,
        summary={
            "total_cost_savings": round(float(total_cost_savings), 2),
            "total_expected_recovery": round(float(total_recovery), 2),
            "average_quantum_stress": round(float(avg_quantum_stress), 4),
            "action_distribution": action_distribution,
            "failed_customers": failed_customers
        }
    )


@app.get("/api/v1/config/actions")
async def get_action_config():
    """Get action costs and effectiveness configuration"""
    from src.orchestration.decision_pipeline import ACTION_COSTS, ACTION_EFFECTIVENESS
    
    return {
        "action_costs": ACTION_COSTS,
        "action_effectiveness": {
            k: v.tolist() for k, v in ACTION_EFFECTIVENESS.items()
        },
        "behavioral_states": ["WILLING", "CONSTRAINED", "AVOIDANT"]
    }


@app.get("/api/v1/config/schema")
async def get_input_schema():
    """Get customer data input schema"""
    return {
        "required_fields": [
            "customer_id",
            "emi_amount",
            "outstanding_balance"
        ],
        "optional_fields": [
            "current_dpd",
            "missed_emi_6m",
            "on_time_payment_ratio_12m",
            "dpd_trend_slope_30d",
            "response_rate",
            "broken_ptp_count_90d",
            "snapshot_date",
            "origination_date",
            "phone_number",
            "risk_bucket"
        ],
        "behavioral_features": [
            "current_dpd",
            "missed_emi_6m",
            "on_time_payment_ratio_12m",
            "dpd_trend_slope_30d",
            "response_rate",
            "broken_ptp_count_90d"
        ]
    }


@app.get("/api/v1/portfolio/customers", response_model=PortfolioResponse)
async def get_portfolio_customers(
    limit: Optional[int] = None,
    offset: int = 0,
    refresh: bool = False,
):
    """
    Get all customers from the training dataset with AI, Quantum, and Integrated outputs.
    Use limit/offset for pagination; refresh=true to recompute and refresh cache.
    """
    customers = _load_portfolio_cache(force_refresh=refresh)
    total = len(customers)
    if limit is not None:
        sliced = customers[offset: offset + limit]
    else:
        sliced = customers[offset:]

    return PortfolioResponse(total_customers=total, customers=sliced)


@app.get("/api/v1/portfolio/customers/{customer_id}", response_model=PortfolioCustomerDetailResponse)
async def get_portfolio_customer_detail(customer_id: str):
    """
    Get detailed customer information with recommended action and alternative action scenarios.
    """
    if _portfolio_result_map is not None and customer_id in _portfolio_result_map:
        result = _portfolio_result_map[customer_id]
        row = _portfolio_row_map.get(customer_id, {}) if _portfolio_row_map else {}
    else:
        row = _find_customer_row(customer_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Customer not found.")

        if _pipeline is None:
            raise HTTPException(status_code=503, detail="Models not loaded.")

        customer_input = _build_customer_input(row)
        run_result = _pipeline.run(customer_input)
        ai_layer = dict(run_result["ai_layer"])
        ai_layer["risk_score"] = _clamp01(ai_layer.get("risk_score"))
        ai_layer["payment_probability"] = _clamp01(ai_layer.get("payment_probability"))
        ai_layer["expected_delay_days"] = max(float(ai_layer.get("expected_delay_days", 0.0)), 0.0)
        result = {
            "customer_input": customer_input,
            "ai_layer": ai_layer,
            "quantum_layer": run_result["quantum_layer"],
            "recommended_action": run_result["recommended_action"],
            "quantum_stress": run_result["quantum_stress"],
            "recovery_projection": run_result["recovery_projection"],
        }
    identity = _load_identity_map().get(customer_id, {})

    ai_layer = result["ai_layer"]
    quantum_layer = result["quantum_layer"]
    recommended_action = result["recommended_action"]
    customer_input = result["customer_input"]

    other_actions = []
    for action in ACTION_COSTS.keys():
        if action == recommended_action:
            continue
        metrics = _pipeline._calculate_cost_metrics(
            customer=customer_input,
            action=action,
            ai_result=ai_layer,
            qbel_output=quantum_layer
        )
        roi_value = metrics["cost_metrics"]["roi"]
        if not math.isfinite(roi_value):
            roi_value = 0.0
        other_actions.append(
            ActionScenario(
                action=action,
                expected_recovery=metrics["recovery_projection"]["expected_amount"],
                action_cost=metrics["cost_metrics"]["action_cost"],
                roi=roi_value,
                recovery_rate=metrics["recovery_projection"]["recovery_rate"],
                expected_recovery_days=metrics["recovery_projection"]["expected_recovery_days"],
                action_effectiveness=metrics["cost_metrics"]["action_effectiveness"],
            )
        )

    recommended_contact = None
    if "EMAIL" in recommended_action:
        recommended_contact = identity.get("email_address")
    elif recommended_action in {"DIGITAL_REMINDER"}:
        recommended_contact = row.get("Mobile Number") or row.get("mobile_number")
    elif recommended_action in {"SOFT_CALL", "AGENT_CALL"}:
        recommended_contact = row.get("Mobile Number") or row.get("mobile_number")
    elif recommended_action in {"FIELD_VISIT"}:
        recommended_contact = identity.get("home_address")

    return PortfolioCustomerDetailResponse(
        customer_id=customer_id,
        account_id=row.get("account_id"),
        customer_name=identity.get("customer_name"),
        email=identity.get("email_address"),
        address=identity.get("home_address"),
        mobile_number=row.get("Mobile Number") or row.get("mobile_number"),
        current_dpd=_parse_int(row.get("current_dpd"), default=0),
        outstanding_balance=_parse_float(row.get("outstanding_balance")),
        ai_layer=AILayerOutput(**ai_layer),
        quantum_layer=QuantumLayerOutput(
            basis_probs=quantum_layer.get("basis_probs"),
            psi=quantum_layer["psi"],
            dominant_state=quantum_layer["dominant_state"],
        ),
        recommended_action=recommended_action,
        recommended_contact=recommended_contact,
        other_actions=other_actions,
    )


@app.post("/api/v1/portfolio/customers")
async def add_portfolio_customer(payload: AddCustomerInput):
    """
    Append a new customer to data/raw/arthaIQ_ai_layer_synth.csv.
    Missing columns are filled with defaults.
    """
    dataset_path = _get_portfolio_dataset_path()

    with open(dataset_path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)

    row = {col: "" for col in header}

    # Direct field mapping
    data = payload.dict()
    for key, value in data.items():
        if key in row:
            row[key] = value

    # Aliases for dataset column names
    if "Mobile Number" in row:
        row["Mobile Number"] = payload.mobile_number or row["Mobile Number"]
    if "account_id" in row and payload.account_id:
        row["account_id"] = payload.account_id
    if "customer_id" in row:
        row["customer_id"] = payload.customer_id
    # Auto-calculate AI outputs for risk/payment
    if _pipeline is None:
        raise HTTPException(status_code=503, detail="Models not loaded.")

    customer_input = _build_customer_input(row)
    result = _pipeline.run(customer_input)
    ai_layer = result["ai_layer"]

    if "risk_score" in row:
        row["risk_score"] = _clamp01(ai_layer.get("risk_score"))
    if "prob_payment_30d_proxy" in row:
        row["prob_payment_30d_proxy"] = _clamp01(ai_layer.get("payment_probability"))
    if "risk_bucket" in row:
        category = ai_layer.get("risk_category", "")
        row["risk_bucket"] = category.replace(" Risk", "") if category else ""

    # Fill numeric defaults
    numeric_defaults = {
        "secured_flag": 0,
        "loan_amount_original": 0,
        "outstanding_balance": 0,
        "emi_amount": 0,
        "interest_rate_annual": 0,
        "tenure_months": 0,
        "tenure_remaining_months": 0,
        "credit_score": 0,
        "current_dpd": 0,
        "missed_emi_6m": 0,
        "on_time_payment_ratio_12m": 0,
        "dpd_trend_slope_30d": 0,
        "response_rate": 0,
        "broken_ptp_count_90d": 0,
        "prob_payment_30d_proxy": 0,
    }
    for key, default in numeric_defaults.items():
        if key in row and (row[key] is None or row[key] == ""):
            row[key] = default

    # Append
    with open(dataset_path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writerow(row)

    # Invalidate cache to force reload
    global _portfolio_cache, _portfolio_row_map, _portfolio_result_map
    _portfolio_cache = None
    _portfolio_row_map = None
    _portfolio_result_map = None

    return {"status": "ok", "customer_id": payload.customer_id}


@app.get("/api/v1/agent/task-queue", response_model=List[TaskQueueCustomer])
async def get_agent_task_queue(limit: int = 5):
    dataset_path = _get_portfolio_dataset_path()
    customers: List[Dict[str, Any]] = []

    with open(dataset_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            customers.append(row)

    # Sort by highest risk_score then lowest payment probability
    def _score_key(row: Dict[str, Any]):
        risk = _parse_float(row.get("risk_score"))
        prob = _parse_float(row.get("prob_payment_30d_proxy"))
        return (-risk, prob)

    sorted_rows = sorted(customers, key=_score_key)[:limit]
    results: List[TaskQueueCustomer] = []

    for row in sorted_rows:
        customer_input = _build_customer_input(row)
        run_result = _pipeline.run(customer_input) if _pipeline is not None else None
        recommended_action = run_result["recommended_action"] if run_result else "DIGITAL_REMINDER"
        risk_bucket = row.get("risk_bucket")
        priority = "High" if (risk_bucket or "").lower() == "high" else "Medium"

        results.append(
            TaskQueueCustomer(
                customer_id=row.get("customer_id"),
                account_id=row.get("account_id"),
                current_dpd=_parse_int(row.get("current_dpd")),
                risk_score=_clamp01(row.get("risk_score")),
                payment_probability=_clamp01(row.get("prob_payment_30d_proxy")),
                recommended_action=recommended_action,
                risk_bucket=risk_bucket,
                priority=priority,
            )
        )

    return results


@app.post("/api/v1/outcomes")
async def submit_outcome(payload: OutcomeInput):
    """
    Update outcome columns in the dataset and return updated quantum state + next action.
    """
    if _pipeline is None:
        raise HTTPException(status_code=503, detail="Models not loaded.")

    dataset_path = _get_portfolio_dataset_path()

    with open(dataset_path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []

    required_cols = ["last_outcome", "outcome_notes", "outcome_timestamp"]
    for col in required_cols:
        if col not in header:
            header.append(col)
            for r in rows:
                r[col] = ""

    matched = None
    for r in rows:
        if r.get("customer_id") == payload.customer_id:
            matched = r
            break
        if payload.account_id and r.get("account_id") == payload.account_id:
            matched = r
            break

    if matched is None:
        raise HTTPException(status_code=404, detail="Customer not found.")

    matched["last_outcome"] = payload.outcome
    matched["outcome_notes"] = payload.notes or ""
    matched["outcome_timestamp"] = datetime.now().isoformat()

    with open(dataset_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)

    # Invalidate cache
    global _portfolio_cache, _portfolio_row_map, _portfolio_result_map
    _portfolio_cache = None
    _portfolio_row_map = None
    _portfolio_result_map = None

    customer_input = _build_customer_input(matched)
    result = _pipeline.run(customer_input)

    return {
        "quantum_layer": result["quantum_layer"],
        "recommended_action": result["recommended_action"],
        "quantum_stress": result["quantum_stress"],
    }

# =====================================================================
# Error Handlers
# =====================================================================

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": f"Invalid input: {str(exc)}"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please check logs."},
    )


# =====================================================================
# Entry Point
# =====================================================================

if __name__ == "__main__":
    port = int(os.getenv("API_PORT", "8000"))
    host = os.getenv("API_HOST", "0.0.0.0")
    
    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
