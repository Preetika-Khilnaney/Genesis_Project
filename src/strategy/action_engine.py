class ActionEngine:
    """
    Converts AI + Quantum signals into a concrete collection action.
    """

    def __init__(self):
        # Action labels are centralized here (easy to change later)
        self.ACTIONS = {
            "DIGITAL_REMINDER": "Send SMS / WhatsApp reminder",
            "SOFT_CALL": "Automated / agent-assisted call",
            "AGENT_CALL": "Human agent call",
            "FIELD_VISIT": "Field collection visit",
            "NO_ACTION": "No action required"
        }

    # ---------------------------------------------------------
    # Core decision logic
    # ---------------------------------------------------------
    def select_action(self, ai_result: dict, qbel_output: dict) -> str:
        """
        Determines the best action based on:
        - Risk
        - Payment probability
        - Expected delay
        - Quantum behavioral intent
        """

        risk_category = ai_result["risk_category"]
        payment_prob = ai_result["payment_probability"]
        expected_delay = ai_result["expected_delay_days"]

        dominant_state = qbel_output["dominant_state"]
        psi = qbel_output["psi"]

        # -------------------------------------------------
        # Rule-based fusion (v1 — interpretable & safe)
        # -------------------------------------------------

        # 1. Very safe customers
        if risk_category == "Low Risk" and payment_prob > 0.85:
            return "NO_ACTION"

        # 2. Willing but slightly delayed → gentle nudge
        if dominant_state == "WILLING" and expected_delay <= 7:
            return "DIGITAL_REMINDER"

        # 3. Constrained customers → empathetic outreach
        if dominant_state == "CONSTRAINED":
            if expected_delay <= 15:
                return "SOFT_CALL"
            else:
                return "AGENT_CALL"

        # 4. Avoidant behavior → escalation
        if dominant_state == "AVOIDANT":
            if payment_prob < 0.4:
                return "FIELD_VISIT"
            else:
                return "AGENT_CALL"

        # 5. Medium risk fallback
        if risk_category == "Medium Risk":
            return "SOFT_CALL"

        # 6. High risk fallback
        if risk_category == "High Risk":
            return "AGENT_CALL"

        # 7. Absolute fallback (should rarely hit)
        return "DIGITAL_REMINDER"
