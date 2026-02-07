import numpy as np

STATE_IDX = {
    "WILLING": 0,
    "CONSTRAINED": 1,
    "AVOIDANT": 2
}

ACTIONS = {
    "SMS_REMINDER": {"cost": 1, "friction": 1},
    "WHATSAPP_NUDGE": {"cost": 1.5, "friction": 1},
    "CALL_AGENT": {"cost": 5, "friction": 3},
    "OFFER_RESTRUCTURE": {"cost": 8, "friction": 2},
    "ESCALATE_HUMAN": {"cost": 12, "friction": 4},
    "NO_ACTION": {"cost": 0, "friction": 0}
}

INTENT_EFFECTIVENESS = {
    "SMS_REMINDER":        np.array([0.9, 0.6, 0.2]),
    "WHATSAPP_NUDGE":      np.array([0.8, 0.6, 0.3]),
    "CALL_AGENT":          np.array([0.6, 0.7, 0.6]),
    "OFFER_RESTRUCTURE":   np.array([0.4, 0.9, 0.3]),
    "ESCALATE_HUMAN":      np.array([0.2, 0.5, 0.8]),
    "NO_ACTION":           np.array([0.1, 0.1, 0.1])
}

class ActionEngine:
    """
    Combines AI predictions + Quantum Behavioral State
    to select the most efficient collection action.
    """

    def select_action(self, risk, payment_prob, delay_days, psi):
        scores = {}

        # urgency grows with risk and delay
        urgency = min(1.0, 0.5 * risk + 0.01 * delay_days)

        for action, meta in ACTIONS.items():
            intent_alignment = np.dot(psi, INTENT_EFFECTIVENESS[action])

            expected_recovery = payment_prob * intent_alignment * urgency

            penalty = meta["cost"] + meta["friction"]

            score = expected_recovery - 0.1 * penalty
            scores[action] = score

        best_action = max(scores, key=scores.get)

        return best_action, scores
# 1. AI layer prediction
risk, prob, delay = ai_system.predict(new_customer)

# 2. Quantum behavioral inference
psi = qbel_model.forward(qbel_features, qbel_params)

# 3. Strategy decision
engine = ActionEngine()
action, score_table = engine.select_action(
    risk=risk,
    payment_prob=prob,
    delay_days=delay,
    psi=psi
)

print("Behavioral ψ:", psi)
print("Recommended action:", action)
print("Action scores:", score_table)
