import numpy as np
from src.strategy.action_engine import ActionEngine
from src.quantum.qbel_inference import run_qbel_inference
import json
import os


# ---------------------------------------------------------
# Action Cost & Effectiveness Configuration
# ---------------------------------------------------------
ACTION_COSTS = {
    "NO_ACTION": 0.0,
    "DIGITAL_REMINDER": 1.0,        # SMS/WhatsApp cost
    "SOFT_CALL": 5.0,               # Automated call cost
    "AGENT_CALL": 12.0,             # Human agent call cost
    "FIELD_VISIT": 30.0             # Field visit cost
}

# Effectiveness multipliers per behavioral state [WILLING, CONSTRAINED, AVOIDANT]
ACTION_EFFECTIVENESS = {
    "NO_ACTION": np.array([0.95, 0.60, 0.20]),
    "DIGITAL_REMINDER": np.array([0.90, 0.65, 0.25]),
    "SOFT_CALL": np.array([0.85, 0.75, 0.40]),
    "AGENT_CALL": np.array([0.70, 0.85, 0.65]),
    "FIELD_VISIT": np.array([0.60, 0.80, 0.85])
}

# Baseline strategy (traditional rule-based)
BASELINE_STRATEGY = {
    "Low Risk": "DIGITAL_REMINDER",
    "Medium Risk": "AGENT_CALL",
    "High Risk": "FIELD_VISIT"
}


class ArthaIQDecisionPipeline:
    """
    Full decision orchestration pipeline:

    Classical AI Layer
        → Quantum Behavioral Encoding Layer (QBEL)
        → Quantum Stress Index
        → Final Risk Band (Hybrid)
        → Action Engine
    """

    def __init__(self, ai_layer, qbel_params, qbel_meta_path="data/processed/qbel_meta.json"):
        """
        Parameters
        ----------
        ai_layer : ArthaIAILayer
            Loaded classical AI layer

        qbel_params : np.ndarray
            Trained QBEL circuit parameters
        """
        self.ai_layer = ai_layer
        self.qbel_params = qbel_params
        self.action_engine = ActionEngine()

        # Load QBEL metadata if available
        self.qbel_meta = None
        if qbel_meta_path and os.path.exists(qbel_meta_path):
            with open(qbel_meta_path, "r", encoding="utf-8") as f:
                self.qbel_meta = json.load(f)

    # ---------------------------------------------------------
    # Cost & Efficiency Calculation
    # ---------------------------------------------------------
    def _calculate_cost_metrics(self, customer: dict, action: str,
                                 ai_result: dict, qbel_output: dict) -> dict:
        """
        Calculates operational cost, expected recovery, and efficiency metrics.

        Returns
        -------
        dict with cost_metrics, optimization, and recovery_projection
        """
        # Get customer financial data
        emi_amount = customer.get("emi_amount", 0)
        outstanding_balance = customer.get("outstanding_balance", 0)

        # Action cost
        action_cost = ACTION_COSTS.get(action, 0.0)

        # Calculate action effectiveness based on behavioral state
        psi = np.array(qbel_output["psi"])
        effectiveness = np.dot(psi, ACTION_EFFECTIVENESS[action])

        # Expected recovery calculation
        payment_prob = ai_result["payment_probability"]
        expected_recovery = emi_amount * payment_prob * effectiveness

        # Net value and ROI
        net_value = expected_recovery - action_cost
        roi = (net_value / action_cost * 100) if action_cost > 0 else float('inf')
        cost_efficiency_score = expected_recovery / action_cost if action_cost > 0 else expected_recovery

        # Baseline comparison (what traditional system would do)
        risk_category = ai_result["risk_category"]
        baseline_action = BASELINE_STRATEGY.get(risk_category, "AGENT_CALL")
        baseline_cost = ACTION_COSTS.get(baseline_action, 0.0)
        baseline_effectiveness = np.dot(psi, ACTION_EFFECTIVENESS[baseline_action])
        baseline_recovery = emi_amount * payment_prob * baseline_effectiveness

        # Cost savings
        cost_savings = baseline_cost - action_cost
        cost_reduction_pct = (cost_savings / baseline_cost * 100) if baseline_cost > 0 else 0.0

        # Recovery improvement
        recovery_improvement = expected_recovery - baseline_recovery
        recovery_improvement_pct = (recovery_improvement / baseline_recovery * 100) if baseline_recovery > 0 else 0.0

        return {
            "cost_metrics": {
                "action_cost": float(action_cost),
                "expected_recovery": float(expected_recovery),
                "net_value": float(net_value),
                "roi": float(roi),
                "cost_efficiency_score": float(cost_efficiency_score),
                "action_effectiveness": float(effectiveness)
            },
            "optimization": {
                "baseline_action": baseline_action,
                "baseline_cost": float(baseline_cost),
                "baseline_expected_recovery": float(baseline_recovery),
                "cost_savings": float(cost_savings),
                "cost_reduction_pct": float(cost_reduction_pct),
                "recovery_improvement": float(recovery_improvement),
                "recovery_improvement_pct": float(recovery_improvement_pct)
            },
            "recovery_projection": {
                "expected_amount": float(expected_recovery),
                "outstanding_balance": float(outstanding_balance),
                "recovery_rate": float(expected_recovery / outstanding_balance * 100) if outstanding_balance > 0 else 0.0,
                "expected_recovery_days": float(ai_result["expected_delay_days"])
            }
        }


    # ---------------------------------------------------------
    # Main pipeline entrypoint
    # ---------------------------------------------------------
    def run(self, customer: dict) -> dict:
        """
        Executes the full decision pipeline for one customer.

        Returns
        -------
        dict with keys:
        - ai_layer
        - quantum_layer
        - quantum_stress
        - final_risk_band
        - recommended_action
        - cost_metrics
        - optimization
        - recovery_projection
        """

        # -------------------------------------------------
        # 1. Classical AI inference
        # -------------------------------------------------
        ai_result = self.ai_layer.predict(customer)

        # -------------------------------------------------
        # 2. Prepare features for Quantum Layer
        # (behavioral + interaction signals only)
        # -------------------------------------------------
        if self.qbel_meta and "feature_cols" in self.qbel_meta:
            feature_cols = self.qbel_meta["feature_cols"]
        else:
            feature_cols = [
                "current_dpd",
                "missed_emi_6m",
                "on_time_payment_ratio_12m",
                "dpd_trend_slope_30d",
                "response_rate",
                "broken_ptp_count_90d",
            ]

        qbel_features = np.array([
            customer.get(col, 0) for col in feature_cols
        ], dtype=float)

        # -------------------------------------------------
        # 3. Quantum Behavioral Inference
        # -------------------------------------------------
        qbel_output = run_qbel_inference(
            features=qbel_features,
            trained_params=self.qbel_params,
            meta=self.qbel_meta,
        )

        # qbel_output structure:
        # {
        #   "basis_probs": {...},
        #   "psi": [P_willing, P_constrained, P_avoidant],
        #   "dominant_state": "WILLING" | "CONSTRAINED" | "AVOIDANT"
        # }

        # -------------------------------------------------
        # 4. Quantum Stress Index (scalar)
        # -------------------------------------------------
        psi = qbel_output["psi"]

        quantum_stress = (
            0.0 * psi[0] +    # WILLING
            0.5 * psi[1] +    # CONSTRAINED
            1.0 * psi[2]      # AVOIDANT
        )

        # -------------------------------------------------
        # 5. Final Risk Band (AI + Quantum fusion)
        # -------------------------------------------------
        ai_risk = ai_result["risk_category"]

        if ai_risk == "Low Risk":
            final_risk_band = "LOW" if quantum_stress < 0.3 else "MEDIUM"
        elif ai_risk == "Medium Risk":
            final_risk_band = "MEDIUM" if quantum_stress < 0.5 else "HIGH"
        else:
            final_risk_band = "HIGH"

        # -------------------------------------------------
        # 6. Action selection
        # -------------------------------------------------
        action = self.action_engine.select_action(
            ai_result=ai_result,
            qbel_output=qbel_output
        )

        # -------------------------------------------------
        # 7. Cost & Efficiency Metrics (NEW)
        # -------------------------------------------------
        metrics = self._calculate_cost_metrics(
            customer=customer,
            action=action,
            ai_result=ai_result,
            qbel_output=qbel_output
        )

        # -------------------------------------------------
        # 8. Final structured output
        # -------------------------------------------------
        return {
            "ai_layer": ai_result,
            "quantum_layer": qbel_output,
            "quantum_stress": float(quantum_stress),
            "final_risk_band": final_risk_band,
            "recommended_action": action,
            **metrics  # Unpacks cost_metrics, optimization, recovery_projection
        }
