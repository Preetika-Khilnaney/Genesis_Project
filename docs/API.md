# ArthaIQ API Documentation

## Overview

The ArthaIQ API is a FastAPI-based REST service that exposes the quantum-enhanced portfolio decision pipeline. It provides endpoints for analyzing individual customers and batch processing multiple customers.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. Production deployments should add authentication middleware.

## Endpoints

### 1. Health Check

Check if the API is running and models are loaded.

```http
GET /health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "models_loaded": true,
  "timestamp": "2024-02-06T10:42:00.000000"
}
```

### 2. Single Customer Decision

Get decision recommendation for a single customer.

```http
POST /api/v1/decision
Content-Type: application/json
```

**Request:**
```json
{
  "customer_id": "CUST-001",
  "emi_amount": 5000,
  "outstanding_balance": 50000,
  "current_dpd": 15,
  "missed_emi_6m": 2,
  "on_time_payment_ratio_12m": 0.75,
  "dpd_trend_slope_30d": 0.5,
  "response_rate": 0.4,
  "broken_ptp_count_90d": 1
}
```

**Response (200 OK):**
```json
{
  "customer_id": "CUST-001",
  "timestamp": "2024-02-06T10:42:00.000000",
  "ai_layer": {
    "risk_score": 0.65,
    "risk_category": "High Risk",
    "payment_probability": 0.45,
    "expected_delay_days": 30.5
  },
  "quantum_layer": {
    "psi": [0.2, 0.3, 0.5],
    "dominant_state": "AVOIDANT",
    "basis_probs": {
      "willing": 0.2,
      "constrained": 0.3,
      "avoidant": 0.5
    }
  },
  "quantum_stress": 0.65,
  "final_risk_band": "HIGH",
  "recommended_action": "AGENT_CALL",
  "cost_metrics": {
    "action_cost": 12.0,
    "expected_recovery": 2250.0,
    "net_value": 2238.0,
    "roi": 18650.0,
    "cost_efficiency_score": 187.5,
    "action_effectiveness": 0.65
  },
  "optimization": {
    "baseline_action": "FIELD_VISIT",
    "baseline_cost": 30.0,
    "baseline_expected_recovery": 1800.0,
    "cost_savings": 18.0,
    "cost_reduction_pct": 60.0,
    "recovery_improvement": 450.0,
    "recovery_improvement_pct": 25.0
  },
  "recovery_projection": {
    "expected_amount": 2250.0,
    "outstanding_balance": 50000,
    "recovery_rate": 4.5,
    "expected_recovery_days": 30.5
  }
}
```

**Error Responses:**
- 400 Bad Request: Invalid customer data
- 503 Service Unavailable: Models not loaded

### 3. Batch Customer Decisions

Process decisions for multiple customers.

```http
POST /api/v1/batch-decision
Content-Type: application/json
```

**Request:**
```json
[
  {
    "customer_id": "CUST-001",
    "emi_amount": 5000,
    "outstanding_balance": 50000,
    ...
  },
  {
    "customer_id": "CUST-002",
    "emi_amount": 3000,
    "outstanding_balance": 30000,
    ...
  }
]
```

**Response (200 OK):**
```json
{
  "total_customers": 2,
  "successful": 2,
  "failed": 0,
  "decisions": [
    { /* DecisionResponse */ },
    { /* DecisionResponse */ }
  ],
  "summary": {
    "total_cost_savings": 450.50,
    "total_expected_recovery": 75000.00,
    "average_quantum_stress": 0.5234,
    "action_distribution": {
      "AGENT_CALL": 1,
      "SOFT_CALL": 1
    },
    "failed_customers": []
  }
}
```

### 4. Action Configuration

Get action costs and effectiveness configuration.

```http
GET /api/v1/config/actions
```

**Response (200 OK):**
```json
{
  "action_costs": {
    "NO_ACTION": 0.0,
    "DIGITAL_REMINDER": 1.0,
    "SOFT_CALL": 5.0,
    "AGENT_CALL": 12.0,
    "FIELD_VISIT": 30.0
  },
  "action_effectiveness": {
    "NO_ACTION": [0.95, 0.60, 0.20],
    "DIGITAL_REMINDER": [0.90, 0.65, 0.25],
    "SOFT_CALL": [0.85, 0.75, 0.40],
    "AGENT_CALL": [0.70, 0.85, 0.65],
    "FIELD_VISIT": [0.60, 0.80, 0.85]
  },
  "behavioral_states": ["WILLING", "CONSTRAINED", "AVOIDANT"]
}
```

The effectiveness arrays represent [Willing, Constrained, Avoidant] probabilities respectively.

### 5. Input Schema

Get the input schema for customer data.

```http
GET /api/v1/config/schema
```

**Response (200 OK):**
```json
{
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
```

## Data Types and Constraints

### CustomerInput

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| customer_id | string | Required | Unique customer identifier |
| emi_amount | number | Required, ≥ 0 | Monthly EMI amount (₹) |
| outstanding_balance | number | Required, ≥ 0 | Outstanding loan balance (₹) |
| current_dpd | integer | Optional, ≥ 0 | Days past due |
| missed_emi_6m | integer | Optional, ≥ 0 | Missed EMIs in last 6 months |
| on_time_payment_ratio_12m | number | Optional, 0-1 | Ratio of on-time payments in 12 months |
| dpd_trend_slope_30d | number | Optional | DPD trend slope (last 30 days) |
| response_rate | number | Optional, 0-1 | Response rate to communications |
| broken_ptp_count_90d | integer | Optional, ≥ 0 | Count of broken promises to pay |
| snapshot_date | string | Optional | Date of data snapshot (YYYY-MM-DD) |
| origination_date | string | Optional | Loan origination date (YYYY-MM-DD) |
| phone_number | string | Optional | Customer phone number |
| risk_bucket | string | Optional | Risk classification |

### Behavioral States

- **WILLING**: Customer is likely to pay (willing behavior)
- **CONSTRAINED**: Customer has constraints but may pay with right action (constrained behavior)  
- **AVOIDANT**: Customer is avoiding contact/payment (avoidant behavior)

### Risk Categories

- **Low Risk**: Risk score < 0.3
- **Medium Risk**: Risk score 0.3 - 0.6
- **High Risk**: Risk score > 0.6

### Final Risk Bands

- **LOW**: Low AI risk + low quantum stress
- **MEDIUM**: Medium AI risk or moderate quantum stress
- **HIGH**: High AI risk or high quantum stress

### Recommended Actions

By increasing cost/intensity:
1. **NO_ACTION**: No intervention
2. **DIGITAL_REMINDER**: SMS/WhatsApp reminder (₹1.0)
3. **SOFT_CALL**: Automated call (₹5.0)
4. **AGENT_CALL**: Human agent call (₹12.0)
5. **FIELD_VISIT**: Field visit intervention (₹30.0)

## Error Handling

The API uses standard HTTP status codes:

| Code | Meaning |
|------|---------|
| 200 | OK - Request succeeded |
| 400 | Bad Request - Invalid input |
| 500 | Internal Server Error - Server error |
| 503 | Service Unavailable - Models not loaded |

Error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Rate Limiting

Currently no rate limiting is implemented. Production deployments should add rate limiting middleware.

## Example Usage

### Python

```python
import requests

API_BASE = "http://localhost:8000"

customer = {
    "customer_id": "CUST-001",
    "emi_amount": 5000,
    "outstanding_balance": 50000,
    "current_dpd": 15,
    "missed_emi_6m": 2,
    "on_time_payment_ratio_12m": 0.75
}

response = requests.post(f"{API_BASE}/api/v1/decision", json=customer)
decision = response.json()
print(f"Recommended action: {decision['recommended_action']}")
print(f"Expected recovery: ₹{decision['recovery_projection']['expected_amount']}")
```

### JavaScript/TypeScript

```typescript
const API_BASE = "http://localhost:8000";

const customer = {
  customer_id: "CUST-001",
  emi_amount: 5000,
  outstanding_balance: 50000,
  current_dpd: 15,
  missed_emi_6m: 2,
  on_time_payment_ratio_12m: 0.75
};

const response = await fetch(`${API_BASE}/api/v1/decision`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(customer)
});

const decision = await response.json();
console.log(`Recommended action: ${decision.recommended_action}`);
```

### cURL

```bash
curl -X POST http://localhost:8000/api/v1/decision \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST-001",
    "emi_amount": 5000,
    "outstanding_balance": 50000,
    "current_dpd": 15,
    "missed_emi_6m": 2,
    "on_time_payment_ratio_12m": 0.75
  }'
```

## Interactive API Documentation

Once the API is running, you can access interactive documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Changelog

### v1.0.0 (2024-02-06)
- Initial release
- Single customer decision endpoint
- Batch processing endpoint
- Configuration endpoints
- Full API documentation
