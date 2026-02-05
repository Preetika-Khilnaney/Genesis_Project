import numpy as np
from src.strategy.action_engine import ActionEngine
from src.quantum.qbel_inference import run_qbel_inference


class ArthaIQDecisionPipeline:
    """
    Full decision orchestration pipeline:

    Classical AI Layer
        → Quantum Behavioral Encoding Layer (QBEL)
        → Quantum Stress Index
        → Final Risk Band (Hybrid)
        → Action Engine
    """

    def __init__(self, ai_layer, qbel_params):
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
        """

        # -------------------------------------------------
        # 1. Classical AI inference
        # -------------------------------------------------
        ai_result = self.ai_layer.predict(customer)

        # -------------------------------------------------
        # 2. Prepare features for Quantum Layer
        # (behavioral + interaction signals only)
        # -------------------------------------------------
        qbel_features = np.array([
            customer.get("current_dpd", 0),
            customer.get("missed_emi_6m", 0),
            customer.get("on_time_payment_ratio_12m", 0),
            customer.get("dpd_trend_slope_30d", 0),
            customer.get("response_rate", 0),
            customer.get("broken_ptp_count_90d", 0),
        ], dtype=float)

        # Defensive normalization (QBEL expects [0,1])
        qbel_features = np.clip(qbel_features, 0.0, 1.0)

        # -------------------------------------------------
        # 3. Quantum Behavioral Inference
        # -------------------------------------------------
        qbel_output = run_qbel_inference(
            features=qbel_features,
            trained_params=self.qbel_params,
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
        # 7. Final structured output
        # -------------------------------------------------
        return {
            "ai_layer": ai_result,
            "quantum_layer": qbel_output,
            "quantum_stress": float(quantum_stress),
            "final_risk_band": final_risk_band,
            "recommended_action": action,
        }
